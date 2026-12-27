# This file is part of REANA.
# Copyright (C) 2024, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.


# This script contains the step definitions for the Gherkin feature file tests.
#
# It should be not run directly. Rather, the functions defined here should be imported and
# mapped to the corresponding steps in the feature file.
#
# An example of this is done in the `parse_and_run_tests` function of the
#  `gherkin_parser/parser.py` method.

# This module is not commented using a docstring to avoid it becoming part of the Sphinx documentation page.
# noqa: D100

import hashlib
import json
import re
import zlib
import inspect
from functools import partial, update_wrapper
from typing import List, Dict
from reana_commons.gherkin_parser.errors import StepSkipped
from reana_commons.gherkin_parser.data_fetcher import DataFetcherBase
from datetime import datetime
from reana_commons.config import WORKFLOW_TIME_FORMAT as DATETIME_FORMAT


def given(step_pattern):
    """Decorate to mark a function as a given step."""

    def wrapper(func):
        func._step_keyword = "given"
        func._step_type = "Context"
        try:
            func._step_pattern.append(step_pattern)
        except Exception:
            func._step_pattern = [step_pattern]
        return func

    return wrapper


def when(step_pattern):
    """Decorate to mark a function as a given step."""

    def wrapper(func):
        func._step_keyword = "when"
        func._step_type = "Action"
        try:
            func._step_pattern.append(step_pattern)
        except Exception:
            func._step_pattern = [step_pattern]
        return func

    return wrapper


def then(step_pattern):
    """Decorate to mark a function as a given step."""

    def wrapper(func):
        func._step_keyword = "then"
        func._step_type = "Outcome"
        try:
            func._step_pattern.append(step_pattern)
        except Exception:
            func._step_pattern = [step_pattern]

        return func

    return wrapper


def _get_step_definition_lists(fetcher: DataFetcherBase):
    """Return a dictionary containing the lists of all the step definitions in this module.

    The dictionary has three keys: "Outcome", "Action", and "Context".
    Each key contains a list of functions (step definitions) for that step type.
    """
    step_definition_list = {
        "Outcome": [],
        "Action": [],
        "Context": [],
    }
    for type in step_definition_list.keys():
        step_definition_list[type] = [
            (
                update_wrapper(partial(f, data_fetcher=fetcher), f)
                if "data_fetcher" in (inspect.signature(f).parameters)
                else f
            )
            for f in globals().values()
            if callable(f) and hasattr(f, "_step_type") and (f._step_type == type)
        ]
    return step_definition_list


def _fail(reason: str):
    """Fail the current step, explaining the reason to the user."""
    raise AssertionError(reason)


def _get_single_file_size(workflow, filename, data_fetcher) -> Dict:
    """Return a dictionary with the size of a single file.

    The dictionary has two keys: "raw" and "human_readable", which contain the size
    in bytes and in human-readable format, respectively.
    """
    path = _remove_prefixes(filename, ["./", "/"])
    files_info = data_fetcher.list_files(workflow, file_name=path)
    if not files_info:
        _fail(f'No workspace entry matches "{filename}".')
    if len(files_info) > 1:
        _fail(
            f'The workspace contains {len(files_info)} entries matching "{filename}"; '
            "expected exactly one."
        )
    return files_info[0]["size"]


def _get_step_job(workflow, step_name, data_fetcher) -> Dict:
    """Return the most recently created job of the given step, or fail."""
    job_logs = data_fetcher.get_workflow_logs(workflow, steps=[step_name])["logs"][
        "job_logs"
    ]
    # Jobs come in creation order, so the last one is the latest attempt.
    jobs = [job for job in job_logs if job["job_name"] == step_name]
    if not jobs:
        _fail(f'No job was found for the step "{step_name}".')
    return jobs[-1]


def _minutes_limit(n_minutes: str) -> float:
    """Return the duration limit in minutes, or fail if it is not a number."""
    try:
        return float(n_minutes)
    except ValueError:
        _fail(f'The duration limit "{n_minutes}" must be a number of minutes.')


def _get_total_workspace_size(workflow, data_fetcher) -> int:
    """Return the total workspace size, as raw number of bytes."""
    disk_usage = data_fetcher.get_workflow_disk_usage(workflow, {"summarize": True})[
        "disk_usage_info"
    ][0]
    return disk_usage["size"]["raw"]


def _human_readable_to_raw(dim: str) -> int:
    """Convert the size to the raw number of bytes, whether it's in a human-readable format or not.

    Allowed formats are:
    - raw number of bytes (e.g. 1024)
    - human-readable units B/KiB/MiB/GiB/TiB/PiB (e.g. 1 KiB, 1MiB, 1.5GiB, 1TiB, 1PiB)
    - "bytes" suffix (e.g. 1234 bytes, 156632 bytes)
    The conversion is carried out considering multiples of 1024, as per the IEC standard.

    :param dim: The string that represents the size (in human-readable format or raw)
    :return: The equivalent number of bytes
    """
    # Conversion factors
    units = {
        "": 1,
        "bytes": 1,
        "B": 1,
        "KiB": 1024,
        "MiB": 1024**2,
        "GiB": 1024**3,
        "TiB": 1024**4,
        "PiB": 1024**5,
    }

    # Regex pattern to extract size and unit
    pattern = r"(\d+(\.\d+)?)\s*([A-Za-z]*)"
    match = re.match(pattern, dim)

    if match:
        size = float(match.group(1))
        unit = match.group(3)

        # Ensure the unit is supported
        if unit in units:
            return int(size * units[unit])
        else:
            _fail(f'The size "{dim}" has an unknown unit "{unit}".')

    _fail(f'The size "{dim}" cannot be parsed.')


def _is_file_in_workspace(workflow: str, filename: str, data_fetcher) -> bool:
    """Check whether a file is in the workspace of the workflow."""
    parameters = {"summarize": False}
    disk_usage_info = data_fetcher.get_workflow_disk_usage(workflow, parameters)[
        "disk_usage_info"
    ]
    workflow_files = [file["name"] for file in disk_usage_info]
    # When checking, try to add a trailing slash, in case the user forgot it
    return filename in workflow_files or f"/{filename}" in workflow_files


def _strip_quotes(string: str) -> str:
    """Delete the leading and trailing quotes from a string, if present.

    :param string:
    :return: The string without quotes
    """
    return string.strip('"')


def _remove_prefix(string: str, prefix: str) -> str:
    """Remove the prefix from the string, if present.

    :param string: The string from which the prefix has to be removed
    :param prefix: The prefix to be removed
    """
    if string.startswith(prefix):
        return string[len(prefix) :]
    return string


def _remove_prefixes(string: str, prefixes: List[str]) -> str:
    """Remove any of the prefix in the arguments, if present.

    :param string: The string from which the prefix has to be removed
    :param prefixes: The list of prefixes to be removed
    """
    for prefix in prefixes:
        string = _remove_prefix(string, prefix)
    return string


def _job_logs_contain(workflow, content, data_fetcher):
    job_logs = data_fetcher.get_workflow_logs(workflow)["logs"]["job_logs"]
    return any(content in (job["logs"] or "") for job in job_logs)


def _engine_logs_contain(workflow, content, data_fetcher):
    logs = data_fetcher.get_workflow_logs(workflow)["logs"]
    engine_specific = logs["engine_specific"]
    # Engines such as Yadage return structured metadata instead of text.
    engine_specific = (
        json.dumps(engine_specific, ensure_ascii=False) if engine_specific else ""
    )
    return content in (logs["workflow_logs"] or "") + engine_specific


@when("the workflow execution completes")
def _check_workflow_finished(workflow, data_fetcher):
    """
    .. container:: testcase-title.

        Workflow execution completed

    | ``When the workflow execution completes``

    The tests in this scenario will run only if the workflow has completed its execution (regardless of whether
    the execution was successful or not).
    """
    response = data_fetcher.get_workflow_status(workflow)
    if response["status"] not in [
        "finished",
        "failed",
    ]:
        raise StepSkipped(
            f'The execution of the workflow "{workflow}" has not completed yet. Its status is "{response["status"]}"'
        )


@when("the workflow is {status_workflow}")
@when("the workflow status is {status_workflow}")
def _check_workflow_status(workflow, status_workflow, data_fetcher):
    """
    .. container:: testcase-title.

       Status of the workflow

    | ``When the workflow status is {status_workflow}``

    :param status_workflow: The status in which the workflow run has to be in order to run the tests from the scenario

    The tests in this scenario will run only if the workflow is in the specified status.
    """
    status_workflow = _strip_quotes(status_workflow)
    response = data_fetcher.get_workflow_status(workflow)
    if response["status"] != status_workflow:
        raise StepSkipped(
            f'The workflow "{workflow}" is not "{status_workflow}" status. Its status is "{response["status"]}".'
        )


@then("the workflow should be {status_workflow}")
@then("the workflow status should be {status_workflow}")
def _test_workflow_status(workflow, status_workflow, data_fetcher):
    """
    .. container:: testcase-title.

       Status of the workflow

    | ``Then the workflow should be {status_workflow}``
    | ``Then the workflow status should be {status_workflow}``

    :param status_workflow: The status in which the workflow run has to be

    This test will pass only if the workflow is in the specified status.
    """
    status_workflow = _strip_quotes(status_workflow)
    response = data_fetcher.get_workflow_status(workflow)
    if response["status"] != status_workflow:
        _fail(
            f'The status of the workflow "{workflow}" is "{response["status"]}"; '
            f'expected "{status_workflow}".'
        )


@then("the outputs should be included in the workspace")
@then("all the outputs should be included in the workspace")
def workspace_include_all_outputs(workflow, data_fetcher):
    """
    .. container:: testcase-title.

        Presence of all the outputs in the workspace

    | ``Then all the outputs should be included in the workspace``
    | ``Then the outputs should be included in the workspace``

    This test will pass only if the workspace contains all the files and directories
    specified under the "output" section of the REANA specification file.
    """
    specs = data_fetcher.get_workflow_specification(workflow)
    spec_outputs = specs.get("specification", {}).get("outputs", {})
    outputs = (spec_outputs.get("files") or []) + (
        spec_outputs.get("directories") or []
    )
    for filename in outputs:
        if not _is_file_in_workspace(workflow, filename, data_fetcher):
            _fail(f'The workspace does not contain "{filename}".')


@then('the workspace should include "{filename}"')
@then('the workspace should contain "{filename}"')
@then("{filename} should be in the workspace")
def workspace_include_specific_file(workflow, filename, data_fetcher):
    """
    .. container:: testcase-title.

        Presence of a specific file in the workspace

    | ``Then the workspace should include {filename}``
    | ``Then the workspace should contain {filename}``
    | ``Then {filename} should be in the workspace``

    :param filename: The path of the file in the workspace.

    This test will pass only if the workspace contains ``{filename}``.
    """
    filename = _strip_quotes(filename)
    if not _is_file_in_workspace(workflow, filename, data_fetcher):
        _fail(f'The workspace does not contain "{filename}".')


@then("the workspace should not include {filename}")
@then("the workspace should not contain {filename}")
@then("{filename} should not be in the workspace")
def workspace_do_not_include_specific_file(workflow, filename, data_fetcher):
    """
    .. container:: testcase-title.

        Absence of a specific file in the workspace

    | ``Then the workspace should not include {filename}``
    | ``Then the workspace should not contain {filename}``
    | ``Then {filename} should not be in the workspace``

    :param filename: The path of the file in the workspace.

    This test will pass only if the workspace does not contain ``{filename}``.
    """
    filename = _strip_quotes(filename)
    if _is_file_in_workspace(workflow, filename, data_fetcher):
        _fail(f'The workspace contains "{filename}".')


@then('the logs should contain "{content}"')
def logs_contain(workflow, content, data_fetcher):
    """
    .. container:: testcase-title.

        Content of the logs of the workflow

    | ``Then the logs should contain "{content}"``

    :param content: The content that should be inside the logs. Note that this parameter
         MUST be surrounded by quotes.

    This test will pass only if the logs (either engine or job logs) contain ``{content}``.
    """
    if not (
        _engine_logs_contain(workflow, content, data_fetcher)
        or _job_logs_contain(workflow, content, data_fetcher)
    ):
        _fail(f'The logs do not contain "{content}".')


@then('the engine logs should contain "{content}"')
def logs_engine_contain(workflow, content, data_fetcher):
    """
    .. container:: testcase-title.

        Content of the engine logs of the workflow

    | ``Then the engine logs should contain "{content}"``

    :param content: The content that should be inside the engine logs. Note that this parameter
         MUST be surrounded by quotes.

    This test will pass only if the engine logs contain ``{content}``.
    """
    if not _engine_logs_contain(workflow, content, data_fetcher):
        _fail(f'The engine logs do not contain "{content}".')


@then('the job logs should contain "{content}"')
def logs_job_contain(workflow, content, data_fetcher):
    """
    .. container:: testcase-title.

        Content of the job logs of the workflow

    | ``Then the job logs should contain "{content}"``

    :param content: The content that should be inside the engine logs. Note that this parameter
         MUST be surrounded by quotes.

    This test will pass only if the job logs contain ``{content}``.
    """
    if not _job_logs_contain(workflow, content, data_fetcher):
        _fail(f'The job logs do not contain "{content}".')


@then('the job logs for the step {step_name} should contain "{content}"')
@then('the job logs for the {step_name} step should contain "{content}"')
def logs_step_contain(workflow, step_name, content, data_fetcher):
    """
    .. container:: testcase-title.

        Content of the job logs for a particular step

    | ``Then the job logs for the step "{step_name}" should contain "{content}"``
    | ``Then the job logs for the "{step_name}" step should contain "{content}"``

    :param step_name: The name of the step whose logs have to be checked.
    :param content: The content that should be inside the logs. Note that this parameter
         MUST be surrounded by quotes.

    This test will pass only if the job logs relative to the step ``{step_name}`` contain ``{content}``.
    """
    step_name = _strip_quotes(step_name)
    job = _get_step_job(workflow, step_name, data_fetcher)
    if content not in (job["logs"] or ""):
        _fail(f'The job logs for the step "{step_name}" do not contain "{content}".')


@then('the file {filename} should include "{content}"')
@then('the file {filename} should contain "{content}"')
def file_content_contain(workflow, filename, content, data_fetcher):
    """
    .. container:: testcase-title.

        Content of a specific file in the workspace

    | ``Then the file {filename} should include "{content}"``
    | ``Then the file {filename} should include "{content}"``

    :param filename: The path of the file in the workspace.
    :param content: The content that should be inside the file. Note that this parameter
         MUST be surrounded by quotes.

    This test will pass only if the specified file (which has to be in the workspace)
    contains the required ``{content}``.
    """
    filename = _strip_quotes(filename)
    path = filename if filename.startswith("/") else f"/{filename}"
    file_content, file_name, is_archive = data_fetcher.download_file(workflow, path)
    if is_archive:
        raise StepSkipped("This test is not supported for archive files.")
    try:
        text = file_content.decode("utf-8")
    except UnicodeDecodeError:
        _fail(f'The file "{filename}" is not valid UTF-8 text.')
    if content not in text:
        _fail(f'The file "{filename}" does not contain "{content}".')


@then("the {algorithm} checksum of the file {filename} should be {checksum}")
def file_checksum(workflow, algorithm, filename, checksum, data_fetcher):
    """
    .. container:: testcase-title.

        Checksum of a specific file in the workspace

    | ``Then the {algorithm} checksum of the file {filename} should be {checksum}``

    :param algorithm: The algorithm to use for the checksum. Algorithms supported: ``sha256``, ``sha512``, ``md5``, ``adler32``.
    :param filename: The path of the file in the workspace.
    :param checksum: The expected checksum of the file.

    This test will pass only if the specified file (which has to be in the workspace)
    has the required ``{checksum}``.
    """
    filename = _strip_quotes(filename)
    checksum = _strip_quotes(checksum)
    algorithm = _strip_quotes(algorithm)
    expected_checksum = checksum
    supported_algorithms = {"sha256", "sha512", "md5", "adler32"}
    if algorithm.lower() not in supported_algorithms:
        _fail(
            f'The checksum algorithm "{algorithm}" is not supported; '
            "use sha256, sha512, md5 or adler32."
        )
    file_content, file_name, is_archive = data_fetcher.download_file(workflow, filename)
    # Checksum the file content
    if algorithm.lower() == "adler32":
        h = zlib.adler32(file_content)
        computed_hash = hex(h)[2:]
        checksum = _remove_prefix(checksum.lower(), "0x")
    else:
        h = hashlib.new(algorithm.upper())
        h.update(file_content)
        computed_hash = h.hexdigest()
        checksum = checksum.lower()
    if computed_hash != checksum:
        _fail(
            f'The {algorithm.lower()} checksum of the file "{filename}" '
            f'is "{computed_hash}"; expected "{expected_checksum}".'
        )


@then("the workflow run duration should be less than {n_minutes} minutes")
def duration_minimum_workflow(workflow, n_minutes, data_fetcher):
    """
    .. container:: testcase-title.

        Minimum duration of the workflow

    | ``Then the workflow run duration should be less than {n_minutes} minutes``

    :param n_minutes: The maximum duration, in minutes, of the analysis run.

    This test will pass only if the analysis run took less than ``{n_minutes}`` minutes.
    """
    n_minutes = _strip_quotes(n_minutes)
    limit = _minutes_limit(n_minutes)
    status = data_fetcher.get_workflow_status(workflow)
    run_finished_at = datetime.strptime(
        status["progress"]["run_finished_at"], DATETIME_FORMAT
    )
    run_started_at = datetime.strptime(
        status["progress"]["run_started_at"], DATETIME_FORMAT
    )
    duration = (run_finished_at - run_started_at).total_seconds()
    if duration / 60 >= limit:
        _fail(
            f"The workflow took {duration / 60:.2f} minutes; "
            f"expected less than {n_minutes} minutes."
        )


@then("the duration of the step {step_name} should be less than {n_minutes} minutes")
def duration_minimum_step(workflow, step_name, n_minutes, data_fetcher):
    """
    .. container:: testcase-title.

        Minimum duration of each step of the workflow

    | ``Then the duration of the step {step_name} should be less than {n_minutes} minutes``

    :param step_name: The name of the step whose duration has to be checked.
    :param n_minutes: The maximum duration, in minutes, of the analysis run.

    This test will pass only if the step ``{step_name}`` of the analysis took less than
    ``{n_minutes}`` minutes.
    """
    step_name = _strip_quotes(step_name)
    n_minutes = _strip_quotes(n_minutes)
    limit = _minutes_limit(n_minutes)
    logs_for_step = _get_step_job(workflow, step_name, data_fetcher)
    if not logs_for_step["started_at"] or not logs_for_step["finished_at"]:
        _fail(f'The step "{step_name}" has not finished.')
    duration = (
        datetime.strptime(logs_for_step["finished_at"], DATETIME_FORMAT)
        - datetime.strptime(logs_for_step["started_at"], DATETIME_FORMAT)
    ).total_seconds()
    if duration / 60 >= limit:
        _fail(
            f'The step "{step_name}" took {duration / 60:.2f} minutes; '
            f"expected less than {n_minutes} minutes."
        )


@then("the size of the file {filename} should be exactly {dim}")
def exact_file_size(workflow, filename, dim, data_fetcher):
    """
    .. container:: testcase-title.

        Exact size of a specific file in the workspace

    | ``Then the size of the file {filename} should be {dim} bytes``

    :param filename: The path of the file in the workspace.
    :param dim: The size of the file. This parameter can be expressed either as raw number of bytes or in a human-readable format (e.g. ``1.5 GiB``).

    This test will pass only if the specified file (which has to be in the workspace)
    has the required size ``{dim}``.
    """
    dim = _human_readable_to_raw(_strip_quotes(dim))
    filename = _strip_quotes(filename)
    file_size_dict = _get_single_file_size(workflow, filename, data_fetcher)
    if file_size_dict["raw"] != dim:
        _fail(
            f'The size of the file "{filename}" is {file_size_dict["raw"]} bytes; '
            f"expected {dim} bytes."
        )


@then("the size of the file {filename} should be between {dim1} and {dim2}")
def approximate_file_size(workflow, filename, dim1, dim2, data_fetcher):
    """
    .. container:: testcase-title.

        Approximate size of a specific file in the workspace

    | ``Then the size of the file be between {dim1} and {dim2}``
    | ``Then the size of the file be between {dim1} and {dim2} bytes``

    :param filename: The path of the file in the workspace.
    :param dim1: The lower bound of the file size. This parameter can be expressed as raw number of bytes (e.g. 14336) or as a human-readable string (e.g. 14KiB).
    :param dim2: The upper bound of the file size. This parameter can be expressed as raw number of bytes (e.g. 14336) or as a human-readable string (e.g. 14KiB).

    This test will pass only if the specified file (which has to be in the workspace)
    has a size between ``{dim1}`` and ``{dim2}``.
    """
    dim1_raw = _human_readable_to_raw(_strip_quotes(dim1))
    dim2_raw = _human_readable_to_raw(_strip_quotes(dim2))
    # Reorder the dimensions if needed
    if dim1_raw > dim2_raw:
        dim1_raw, dim2_raw = dim2_raw, dim1_raw
    filename = _strip_quotes(filename)
    file_size_dict = _get_single_file_size(workflow, filename, data_fetcher)
    if not dim1_raw <= file_size_dict["raw"] <= dim2_raw:
        _fail(
            f'The size of the file "{filename}" is {file_size_dict["raw"]} bytes; '
            f"expected between {dim1_raw} and {dim2_raw} bytes."
        )


@then("the workspace size should be less than {dim}")
def workspace_size_maximum(workflow, dim, data_fetcher):
    """
    .. container:: testcase-title.

        Maximum workspace size

    | ``Then the workspace size should be less than {dim}``

    :param dim: The maximum size of the workspace. This parameter may be expressed either as raw number of bytes (e.g. 14000), or as a human-readable string, in the "X YiB" format (e.g. 15 MiB)

    This test will pass only if the total size of the workspace is less than ``{dim}``.
    """
    dim_raw = _human_readable_to_raw(_strip_quotes(dim))
    workspace_dim = _get_total_workspace_size(workflow, data_fetcher)
    if workspace_dim > dim_raw:
        _fail(
            f"The workspace size is {workspace_dim} bytes; "
            f"expected at most {dim_raw} bytes."
        )


@then("the workspace size should be more than {dim}")
def workspace_size_minimum(workflow, dim, data_fetcher):
    """
    .. container:: testcase-title.

        Minimum workspace size

    | ``Then the workspace size should be more than {dim}``

    :param dim: The minimum size of the workspace. This parameter may be expressed either as raw number of bytes (e.g. 14000), or as a human-readable string, in the "X YiB" format (e.g. 15 MiB)

    This test will pass only if the total size of the workspace is more than ``{dim}``.
    """
    dim_raw = _human_readable_to_raw(_strip_quotes(dim))
    workspace_dim = _get_total_workspace_size(workflow, data_fetcher)
    if workspace_dim < dim_raw:
        _fail(
            f"The workspace size is {workspace_dim} bytes; "
            f"expected at least {dim_raw} bytes."
        )
