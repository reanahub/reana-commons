# This file is part of REANA.
# Copyright (C) 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""Test the reasons given for failed analysis test steps."""

import json

import pytest

from reana_commons.gherkin_parser import functions

SHA256_HELLO = "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"


def _reason(step, *args, **kwargs):
    """Return the reason given by a failed step."""
    with pytest.raises(AssertionError) as excinfo:
        step("test-workflow", *args, **kwargs)
    return str(excinfo.value)


def _logs_for_steps(mock_data_fetcher):
    """Make the data fetcher return only the jobs of the requested steps."""
    all_logs = json.loads(mock_data_fetcher.get_workflow_logs.return_value["logs"])

    def get_workflow_logs(workflow, steps=None):
        logs = dict(all_logs)
        if steps:
            logs["job_logs"] = {
                job_id: job
                for job_id, job in all_logs["job_logs"].items()
                if job["name"] in steps
            }
        return {"logs": json.dumps(logs)}

    mock_data_fetcher.get_workflow_logs.side_effect = get_workflow_logs


def test_reason_workflow_status(mock_data_fetcher):
    """Name the actual and the expected status."""
    assert (
        _reason(functions._test_workflow_status, '"failed"', mock_data_fetcher)
        == 'The status of the workflow "test-workflow" is "finished"; expected "failed".'
    )


def test_reason_workspace_content(mock_data_fetcher):
    """Name the missing or unexpected file as written."""
    assert (
        _reason(
            functions.workspace_include_specific_file,
            '"missing.txt"',
            mock_data_fetcher,
        )
        == 'The workspace does not contain "missing.txt".'
    )
    assert (
        _reason(
            functions.workspace_do_not_include_specific_file,
            '"input.txt"',
            mock_data_fetcher,
        )
        == 'The workspace contains "input.txt".'
    )
    mock_data_fetcher.get_workflow_specification.return_value = {
        "specification": {"outputs": {"files": ["plot.png"]}}
    }
    assert (
        _reason(functions.workspace_include_all_outputs, mock_data_fetcher)
        == 'The workspace does not contain "plot.png".'
    )


@pytest.mark.parametrize(
    "step, expected",
    [
        (functions.logs_contain, 'The logs do not contain "absent".'),
        (functions.logs_engine_contain, 'The engine logs do not contain "absent".'),
        (functions.logs_job_contain, 'The job logs do not contain "absent".'),
    ],
)
def test_reason_logs(step, expected, mock_data_fetcher):
    """Name the logs and the missing text."""
    assert _reason(step, "absent", mock_data_fetcher) == expected


def test_reason_step_logs(mock_data_fetcher):
    """Name the step, whether the text is missing everywhere or only there."""
    _logs_for_steps(mock_data_fetcher)
    expected = 'The job logs for the step "job-name-1" do not contain "{}".'
    assert _reason(
        functions.logs_step_contain, "job-name-1", "absent", mock_data_fetcher
    ) == expected.format("absent")
    assert _reason(
        functions.logs_step_contain, "job-name-1", "job 2", mock_data_fetcher
    ) == expected.format("job 2")
    assert (
        _reason(functions.logs_step_contain, "missing", "job", mock_data_fetcher)
        == 'No job was found for the step "missing".'
    )


def test_reason_file_content(mock_data_fetcher):
    """Name the file as written and the missing text."""
    mock_data_fetcher.download_file.return_value = (b"hello", "data.txt", False)
    assert (
        _reason(
            functions.file_content_contain,
            "results/data.txt",
            "absent",
            mock_data_fetcher,
        )
        == 'The file "results/data.txt" does not contain "absent".'
    )
    mock_data_fetcher.download_file.return_value = (b"\x89PNG", "plot.png", False)
    assert (
        _reason(functions.file_content_contain, "plot.png", "x", mock_data_fetcher)
        == 'The file "plot.png" is not valid UTF-8 text.'
    )


def test_reason_file_checksum(mock_data_fetcher):
    """Name the algorithm, the actual and the expected checksum."""
    mock_data_fetcher.download_file.return_value = (b"hello", "data.txt", False)
    assert _reason(
        functions.file_checksum, "SHA256", "data.txt", "0000", mock_data_fetcher
    ) == (
        f'The sha256 checksum of the file "data.txt" is "{SHA256_HELLO}"; '
        'expected "0000".'
    )
    assert (
        _reason(functions.file_checksum, "crc32", "data.txt", "0", mock_data_fetcher)
        == 'The checksum algorithm "crc32" is not supported; '
        "use sha256, sha512, md5 or adler32."
    )


def test_reason_workflow_duration(mock_data_fetcher):
    """Show the duration with two decimals and the limit as written."""
    assert (
        _reason(functions.duration_minimum_workflow, "2", mock_data_fetcher)
        == "The workflow took 3.95 minutes; expected less than 2 minutes."
    )
    mock_data_fetcher.get_workflow_status.reset_mock()
    assert (
        _reason(functions.duration_minimum_workflow, "five", mock_data_fetcher)
        == 'The duration limit "five" must be a number of minutes.'
    )
    mock_data_fetcher.get_workflow_status.assert_not_called()


def test_reason_step_duration(mock_data_fetcher):
    """Name the step, its duration and the limit as written."""
    _logs_for_steps(mock_data_fetcher)
    assert (
        _reason(functions.duration_minimum_step, "job-name-2", "2.5", mock_data_fetcher)
        == 'The step "job-name-2" took 3.38 minutes; expected less than 2.5 minutes.'
    )
    assert (
        _reason(functions.duration_minimum_step, "missing", "5", mock_data_fetcher)
        == 'No job was found for the step "missing".'
    )
    assert (
        _reason(functions.duration_minimum_step, "missing", "five", mock_data_fetcher)
        == 'The duration limit "five" must be a number of minutes.'
    )


def test_reason_file_size(mock_data_fetcher):
    """Show the actual and the expected sizes in bytes."""
    size = {"raw": 2048, "human_readable": "2 KiB"}
    mock_data_fetcher.list_files.return_value = [{"name": "data.txt", "size": size}]
    assert (
        _reason(functions.exact_file_size, "./data.txt", "1 KiB", mock_data_fetcher)
        == 'The size of the file "./data.txt" is 2048 bytes; expected 1024 bytes.'
    )
    assert (
        _reason(
            functions.approximate_file_size,
            "data.txt",
            "4KiB",
            "3KiB",
            mock_data_fetcher,
        )
        == 'The size of the file "data.txt" is 2048 bytes; '
        "expected between 3072 and 4096 bytes."
    )
    mock_data_fetcher.list_files.return_value = []
    assert (
        _reason(functions.exact_file_size, "data.txt", "1 KiB", mock_data_fetcher)
        == 'No workspace entry matches "data.txt".'
    )
    mock_data_fetcher.list_files.return_value = [
        {"name": "a.txt", "size": size},
        {"name": "b.txt", "size": size},
    ]
    assert (
        _reason(functions.exact_file_size, "*.txt", "1 KiB", mock_data_fetcher)
        == 'The workspace contains 2 entries matching "*.txt"; expected exactly one.'
    )


def test_reason_workspace_size(mock_data_fetcher):
    """Show the actual and the expected workspace sizes in bytes."""
    mock_data_fetcher.get_workflow_disk_usage.return_value = {
        "disk_usage_info": [{"name": "", "size": {"raw": 2048}}]
    }
    assert (
        _reason(functions.workspace_size_maximum, "1 KiB", mock_data_fetcher)
        == "The workspace size is 2048 bytes; expected at most 1024 bytes."
    )
    assert (
        _reason(functions.workspace_size_minimum, "1 MiB", mock_data_fetcher)
        == "The workspace size is 2048 bytes; expected at least 1048576 bytes."
    )


@pytest.mark.parametrize(
    "size, expected",
    [
        ("12 XB", 'The size "12 XB" has an unknown unit "XB".'),
        ("abc", 'The size "abc" cannot be parsed.'),
    ],
)
def test_reason_invalid_size(size, expected, mock_data_fetcher):
    """Name the size that cannot be used."""
    assert _reason(functions.workspace_size_maximum, size, mock_data_fetcher) == (
        expected
    )
    mock_data_fetcher.get_workflow_disk_usage.assert_not_called()


def test_outputs_include_directories(mock_data_fetcher):
    """Check the declared output directories as well as the files."""
    mock_data_fetcher.get_workflow_specification.return_value = {
        "specification": {
            "outputs": {"files": ["input.txt"], "directories": ["results"]}
        }
    }
    assert (
        _reason(functions.workspace_include_all_outputs, mock_data_fetcher)
        == 'The workspace does not contain "results".'
    )


def test_engine_logs_with_structured_metadata(mock_data_fetcher):
    """Search structured engine metadata, as returned by Yadage."""
    mock_data_fetcher.get_workflow_logs.return_value = {
        "logs": json.dumps(
            {
                "workflow_logs": "",
                "engine_specific": {"dag": {"nodes": ["fitdata"]}},
                "job_logs": {},
            }
        )
    }
    functions.logs_engine_contain("test-workflow", "fitdata", mock_data_fetcher)
    assert (
        _reason(functions.logs_engine_contain, "absent", mock_data_fetcher)
        == 'The engine logs do not contain "absent".'
    )


def test_checksum_in_upper_case(mock_data_fetcher):
    """Accept a checksum written in upper case."""
    mock_data_fetcher.download_file.return_value = (b"hello", "data.txt", False)
    functions.file_checksum(
        "test-workflow", "sha256", "data.txt", SHA256_HELLO.upper(), mock_data_fetcher
    )


@pytest.mark.parametrize(
    "checksum", ["062c0215", "62c0215", "0x062c0215", "0x62c0215", "062C0215"]
)
def test_adler32_checksum_with_leading_zero(checksum, mock_data_fetcher):
    """Accept an Adler-32 checksum written with or without its leading zeros."""
    mock_data_fetcher.download_file.return_value = (b"hello", "data.txt", False)
    functions.file_checksum(
        "test-workflow", "adler32", "data.txt", checksum, mock_data_fetcher
    )


def test_reason_adler32_checksum(mock_data_fetcher):
    """Show all eight digits of the actual Adler-32 checksum."""
    mock_data_fetcher.download_file.return_value = (b"hello", "data.txt", False)
    assert (
        _reason(
            functions.file_checksum, "adler32", "data.txt", "0000", mock_data_fetcher
        )
        == 'The adler32 checksum of the file "data.txt" is "062c0215"; '
        'expected "0000".'
    )
