# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""REANA-Commons publisher tests."""

import pytest
import requests
from mock import MagicMock, patch

from reana_commons.publisher import WorkflowStatusPublisher

STATUS_URL = "http://127.0.0.1:5000/workflow_status"


@pytest.fixture
def through_job_controller(monkeypatch):
    """Start a workflow engine publishing its status through the job controller."""
    monkeypatch.setenv("REANA_WORKFLOW_STATUS_THROUGH_JOB_CONTROLLER", "true")


class FakeClock:
    """Clock advanced by pauses and by mocked requests."""

    def __init__(self):
        """Start the clock."""
        self.now = 1000.0

    def monotonic(self):
        """Return the current time."""
        return self.now

    def sleep(self, seconds):
        """Advance the clock."""
        self.now += seconds


@pytest.fixture
def clock():
    """Replace the time functions of the publisher with a fake clock."""
    fake_clock = FakeClock()
    with patch("reana_commons.publisher.time", fake_clock):
        yield fake_clock


@pytest.fixture
def session(clock):
    """Mock the HTTP session used to reach the job controller."""
    with patch("reana_commons.publisher.requests.Session") as session_class:
        yield session_class.return_value


def _response(status_code):
    """Return a job controller response with the given status code."""
    return MagicMock(status_code=status_code, ok=status_code < 400, text="reason")


def test_publish_workflow_status_through_job_controller(
    through_job_controller, session
):
    """Send the status to the job controller, ignoring proxy settings."""
    session.post.return_value = _response(200)
    publisher = WorkflowStatusPublisher()
    publisher.publish_workflow_status(
        "workflow-uuid", 1, logs="logs", message={"progress": {}}
    )
    publisher.close()

    session.post.assert_called_once_with(
        STATUS_URL,
        json={
            "workflow_uuid": "workflow-uuid",
            "logs": "logs",
            "status": 1,
            "message": {"progress": {}},
        },
        timeout=15,
    )
    assert session.trust_env is False
    session.close.assert_called_once_with()


def test_publish_workflow_status_retries_job_controller_errors(
    through_job_controller, session
):
    """Retry when the job controller cannot be reached or fails."""
    session.post.side_effect = [
        requests.ConnectionError("refused"),
        _response(503),
        _response(200),
    ]
    WorkflowStatusPublisher().publish_workflow_status("workflow-uuid", 2)
    assert session.post.call_count == 3


@pytest.mark.parametrize(
    "responses, calls",
    [
        ([_response(403)], 1),
        ([_response(503)] * 4, 4),
        ([requests.ConnectionError("refused")] * 4, 4),
    ],
)
def test_publish_workflow_status_reports_job_controller_failures(
    through_job_controller, session, responses, calls
):
    """Report refused status events at once, and failing ones after retries."""
    session.post.side_effect = responses
    with pytest.raises(RuntimeError, match="through the job controller: "):
        WorkflowStatusPublisher().publish_workflow_status("workflow-uuid", 3)
    assert session.post.call_count == calls


@pytest.mark.parametrize("flag", [None, "false"])
def test_publish_workflow_status_to_message_broker(monkeypatch, flag):
    """Publish to the message broker unless engines are told otherwise."""
    if flag is None:
        monkeypatch.delenv(
            "REANA_WORKFLOW_STATUS_THROUGH_JOB_CONTROLLER", raising=False
        )
    else:
        monkeypatch.setenv("REANA_WORKFLOW_STATUS_THROUGH_JOB_CONTROLLER", flag)
    with patch.object(WorkflowStatusPublisher, "_publish") as publish, patch(
        "reana_commons.publisher.requests.Session"
    ) as session_class:
        WorkflowStatusPublisher().publish_workflow_status("workflow-uuid", 1)
    publish.assert_called_once()
    session_class.assert_not_called()


def test_publish_workflow_status_with_connection_to_message_broker(
    through_job_controller,
):
    """Publish to the message broker through a given connection."""
    with patch.object(WorkflowStatusPublisher, "_publish") as publish:
        WorkflowStatusPublisher(connection=MagicMock()).publish_workflow_status(
            "workflow-uuid", 1
        )
    publish.assert_called_once()


def test_publish_workflow_status_within_the_deadline(
    through_job_controller, session, clock
):
    """End all attempts, including pauses, within the deadline."""
    start = clock.now
    timeouts = []

    def time_out(url, json, timeout):
        timeouts.append(timeout)
        clock.now += timeout
        raise requests.Timeout("no response")

    session.post.side_effect = time_out
    with pytest.raises(RuntimeError, match="no response"):
        WorkflowStatusPublisher().publish_workflow_status("workflow-uuid", 3)
    assert timeouts == [15, 15, 15, 9]
    assert clock.now - start == 60


def test_publish_workflow_status_with_no_connection_through_job_controller(
    through_job_controller, session
):
    """Treat a connection of None as no connection given."""
    session.post.return_value = _response(200)
    WorkflowStatusPublisher(connection=None).publish_workflow_status("workflow-uuid", 1)
    session.post.assert_called_once()


@pytest.mark.parametrize("max_retries, expected", [(None, 3), (0, 0)])
def test_publish_workflow_status_with_max_retries(monkeypatch, max_retries, expected):
    """Retry publishing to the message broker as many times as asked."""
    monkeypatch.delenv("REANA_WORKFLOW_STATUS_THROUGH_JOB_CONTROLLER", raising=False)
    connection = MagicMock()
    publisher = WorkflowStatusPublisher(connection=connection, max_retries=max_retries)
    publisher.publish_workflow_status("workflow-uuid", 1)
    ensure = connection.clone.return_value.ensure
    assert ensure.call_args.kwargs["max_retries"] == expected
