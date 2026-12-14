# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2018, 2019, 2020, 2021, 2022, 2023, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.
"""REANA-Commons module to manage AMQP connections on REANA."""

import json
import logging
import os
import time
from typing import List, Optional

import requests
from kombu import Connection, Exchange, Queue

from .config import (
    MQ_CONNECTION_STRING,
    MQ_DEFAULT_EXCHANGE,
    MQ_DEFAULT_FORMAT,
    MQ_DEFAULT_QUEUES,
    MQ_PRODUCER_MAX_RETRIES,
    OPENAPI_SPECS,
)

WORKFLOW_STATUS_THROUGH_JOB_CONTROLLER = "REANA_WORKFLOW_STATUS_THROUGH_JOB_CONTROLLER"
"""Environment variable making workflow engines publish their status through
the job controller of their workflow, instead of to the message broker."""

JOB_CONTROLLER_STATUS_TIMEOUT = 15
"""Timeout in seconds of each attempt to send a status event to the job controller."""

JOB_CONTROLLER_STATUS_DEADLINE = 60
"""Time in seconds within which all attempts to send a status event end."""


class BasePublisher(object):
    """Base publisher to MQ."""

    def __init__(
        self,
        queue,
        routing_key,
        connection=None,
        exchange=None,
        durable=False,
        max_priority=None,
        max_retries=None,
    ):
        """Initialise the BasePublisher class.

        :param connection: A class:`kombu.Connection`, if not provided a
            class:`kombu.Connection` with the default configuration will
            be instantiated.
        :param queue: String which represents the queue the messages will
            be sent to.
        :param routing_key: String which represents the routing key which
            will be used to send the messages, if not provided default
            routing key will be used.
        :param exchange: A class:`kombu.Exchange` where the messages will
            be delivered to, if not provided, it will be instantiated with
            the default configuration.
        :param max_retries: Number of times to retry sending a message, by
            default ``MQ_PRODUCER_MAX_RETRIES``.
        """
        self._max_retries = (
            MQ_PRODUCER_MAX_RETRIES if max_retries is None else max_retries
        )
        self._routing_key = routing_key
        self._exchange = (
            exchange
            if isinstance(exchange, Exchange)
            else Exchange(name=exchange or MQ_DEFAULT_EXCHANGE, type="direct")
        )
        self._queue = (
            queue
            if isinstance(queue, Queue)
            else Queue(
                queue,
                durable=durable,
                exchange=self._exchange,
                routing_key=self._routing_key,
                max_priority=max_priority,
            )
        )
        self._connection = connection or Connection(MQ_CONNECTION_STRING)
        self.producer = self._build_producer()

    def _build_producer(self):
        """Instantiate a class:`kombu.Producer`."""
        return self._connection.Producer(serializer=MQ_DEFAULT_FORMAT)

    @staticmethod
    def __error_callback(exception: Exception, interval: int) -> None:
        """Execute when there is an error while sending a message.

        :param exception: Exception which has been thrown while trying to send
            the message.
        :param interval: Interval in which the message delivery will be
            retried.
        """
        logging.warning(
            f"Error while publishing: {exception}. Retrying in {interval} seconds."
        )

    def _publish(self, msg, priority=None):
        """Publish, handling retries, a message in the queue.

        :param msg: Object which represents the message to be sent in
            the queue. Note that this object should be serializable in the
            configured format (by default JSON).
        :param priority: Message priority.
        """
        connection = self._connection.clone()
        publish = connection.ensure(
            self.producer,
            self.producer.publish,
            errback=self.__error_callback,
            max_retries=self._max_retries,
        )
        publish(
            json.dumps(msg),
            exchange=self._exchange,
            routing_key=self._routing_key,
            declare=[self._queue],
            priority=priority,
        )
        logging.debug("Publisher: message sent: %s", msg)

    def close(self):
        """Close connection."""
        logging.debug("Publisher: closing queue connection")
        self._connection.release()


class WorkflowStatusPublisher(BasePublisher):
    """Progress publisher to MQ."""

    def __init__(self, **kwargs):
        """Initialise the WorkflowStatusPublisher class.

        A workflow engine started with ``REANA_WORKFLOW_STATUS_THROUGH_JOB_CONTROLLER``
        set to ``true`` sends its status to the job controller of its workflow,
        which publishes it to the message broker, unless a connection is given.
        """
        self._job_controller_url = None
        if (
            kwargs.get("connection") is None
            and os.getenv(WORKFLOW_STATUS_THROUGH_JOB_CONTROLLER, "").lower() == "true"
        ):
            self._job_controller_url = "{}/workflow_status".format(
                OPENAPI_SPECS["reana-job-controller"][0]
            )
            return
        queue = "jobs-status"
        if "queue" not in kwargs:
            kwargs["queue"] = "jobs-status"
        if "routing_key" not in kwargs:
            kwargs["routing_key"] = MQ_DEFAULT_QUEUES[queue]["routing_key"]
        if "durable" not in kwargs:
            kwargs["durable"] = MQ_DEFAULT_QUEUES[queue]["durable"]
        super(WorkflowStatusPublisher, self).__init__(**kwargs)

    def publish_workflow_status(self, workflow_uuid, status, logs="", message=None):
        """Publish workflow status using the configured.

        :param workflow_uudid: String which represents the workflow UUID.
        :param status: Integer which represents the status of the workflow,
            this is defined in the `reana-db` `Workflow` models.
        :param logs: String which represents the logs which the workflow
            has produced as output.
        :param message: Dictionary which includes additional information
            can be attached such as the overall progress of the workflow.
        """
        msg = {
            "workflow_uuid": workflow_uuid,
            "logs": logs,
            "status": status,
            "message": message,
        }
        if self._job_controller_url:
            self._send_to_job_controller(msg)
        else:
            self._publish(msg)

    def _send_to_job_controller(self, msg):
        """Send a status event to the job controller, retrying on its errors.

        All attempts, including the pauses between them, end within
        ``JOB_CONTROLLER_STATUS_DEADLINE`` seconds, so that a terminated
        workflow engine sends its final status within its grace period.

        :raises RuntimeError: if the job controller did not accept the event.
        """
        deadline = time.monotonic() + JOB_CONTROLLER_STATUS_DEADLINE
        failure = "no time left"
        session = requests.Session()
        # The job controller is local, so proxy settings do not apply.
        session.trust_env = False
        try:
            for attempt in range(MQ_PRODUCER_MAX_RETRIES + 1):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                try:
                    response = session.post(
                        self._job_controller_url,
                        json=msg,
                        timeout=min(JOB_CONTROLLER_STATUS_TIMEOUT, remaining),
                    )
                except requests.RequestException as error:
                    failure = str(error)
                else:
                    if response.ok:
                        logging.debug("Publisher: message sent: %s", msg)
                        return
                    failure = "{} {}".format(response.status_code, response.text)
                    if response.status_code < 500:
                        break
                interval = attempt + 1
                if (
                    attempt == MQ_PRODUCER_MAX_RETRIES
                    or deadline - time.monotonic() <= interval
                ):
                    break
                logging.warning(
                    f"Error while publishing: {failure}. "
                    f"Retrying in {interval} seconds."
                )
                time.sleep(interval)
        finally:
            session.close()
        raise RuntimeError(
            "Could not publish the workflow status through the job controller: "
            + failure
        )

    def close(self):
        """Close connection."""
        if not self._job_controller_url:
            super(WorkflowStatusPublisher, self).close()


class WorkflowSubmissionPublisher(BasePublisher):
    """Workflow submission publisher."""

    def __init__(self, **kwargs):
        """Initialise the WorkflowSubmissionPublisher class."""
        queue = "workflow-submission"
        super(WorkflowSubmissionPublisher, self).__init__(
            queue,
            MQ_DEFAULT_QUEUES[queue]["routing_key"],
            durable=MQ_DEFAULT_QUEUES[queue]["durable"],
            max_priority=MQ_DEFAULT_QUEUES[queue]["max_priority"],
            **kwargs,
        )

    def publish_workflow_submission(
        self,
        user_id,
        workflow_id_or_name,
        parameters,
        priority=0,
        min_job_memory=0,
        compute_backends: Optional[List[str]] = None,
        uses_dask: bool = False,
        retry_count: Optional[int] = None,
    ):
        """Publish workflow submission parameters."""
        msg = {
            "user": user_id,
            "workflow_id_or_name": workflow_id_or_name,
            "parameters": parameters,
            "priority": priority,
            "min_job_memory": min_job_memory,
            "compute_backends": compute_backends or ["kubernetes"],
            "uses_dask": uses_dask,
        }

        if retry_count:
            msg["retry_count"] = retry_count
        self._publish(msg, priority)
