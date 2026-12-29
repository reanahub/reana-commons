# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.
"""REANA-Commons utils."""

import datetime
import errno
import json
import logging
import os
import shutil
import stat
import subprocess
import sys
import time
import uuid
from hashlib import md5
from pathlib import Path
from typing import Dict, Optional, Tuple

import click
import requests

from reana_commons import workspace
from reana_commons.config import (
    REANA_COMPONENT_NAMING_SCHEME,
    REANA_COMPONENT_PREFIX,
    REANA_COMPONENT_TYPES,
    REANA_JOB_CONTROLLER_CONNECTION_CHECK_SLEEP,
)
from reana_commons.errors import REANAMissingWorkspaceError, REANAWorkspaceError


def click_table_printer(headers, _filter, data, colours=None):
    """Generate space separated output for click commands."""
    _filter = [h.lower() for h in _filter] + [h.upper() for h in _filter]
    header_indexes = [i for i, item in enumerate(headers)]
    if _filter:
        header_indexes = [
            i for i, item in enumerate(headers) if item.upper() in _filter
        ]
    headers = [h for h in headers if not _filter or h in _filter]
    # Maximum header width
    header_widths = [len(h) for h in headers]

    for row in data:
        for i, idx in enumerate(header_indexes):
            # If a row contains an element which is wider update maximum width
            if header_widths[i] < len(str(row[idx])):
                header_widths[i] = len(str(row[idx]))
    # Prepare the format string with the maximum widths
    formatted_output_parts = ["{{:<{0}}}".format(hw) for hw in header_widths]
    formatted_output = "   ".join(formatted_output_parts)
    # Print the table with the headers capitalized
    click.echo(formatted_output.format(*[h.upper() for h in headers]))
    colours = colours if len(colours or []) == len(data) else None
    for i, row in enumerate(data):
        if header_indexes:
            row = [row[i] for i in header_indexes]
        click.secho(
            formatted_output.format(*row),
            fg=colours[i] if colours else None,
        )


def calculate_hash_of_dir(directory, file_list=None):
    """Calculate hash of directory."""
    md5_hash = md5()
    if not os.path.exists(directory):
        return -1

    sorted_by_dirs = sorted(list(os.walk(directory)), key=lambda x: x[2])
    try:
        for subdir, dirs, files in sorted_by_dirs:
            for _file in files:
                file_path = os.path.join(subdir, _file)
                if file_list is not None and file_path not in file_list:
                    continue
                try:
                    _file_object = open(file_path, "rb")
                except Exception:
                    # You can't open the file for some reason
                    _file_object.close()
                    # We return -1 since we cannot ensure that the file that
                    # can not be read, will not change from one execution to
                    # another.
                    return -1
                while 1:
                    # Read file in little chunks
                    buf = _file_object.read(4096)
                    if not buf:
                        break
                    md5_hash.update(md5(buf).hexdigest().encode())
                _file_object.close()
    except Exception:
        return -1
    return md5_hash.hexdigest()


def calculate_job_input_hash(job_spec, workflow_json):
    """Calculate md5 hash of job specification and workflow json."""
    if "workflow_workspace" in job_spec:
        del job_spec["workflow_workspace"]
    job_md5_buffer = md5()
    job_md5_buffer.update(json.dumps(job_spec).encode("utf-8"))
    job_md5_buffer.update(json.dumps(workflow_json).encode("utf-8"))
    return job_md5_buffer.hexdigest()


def calculate_file_access_time(workflow_workspace):
    """Calculate access times of files in workspace."""
    access_times = {}
    for file_path in workspace.walk(workflow_workspace, include_dirs=False):
        try:
            file_stat = workspace.lstat(workflow_workspace, file_path)
        except FileNotFoundError:
            logging.warn(
                f"Could not get stats of '{file_path}' in '{workflow_workspace}' "
                "while calculating access times. "
                "Maybe file was deleted or moved?"
            )
            continue
        if stat.S_ISLNK(file_stat.st_mode):
            continue
        full_path = os.path.join(workflow_workspace, file_path)
        access_times[full_path] = file_stat.st_atime
    return access_times


def copy_openapi_specs(output_path, component):
    """Copy generated and validated openapi specs to reana-commons module.

    This is the *only* mechanism that keeps reana-commons' bundled OpenAPI
    specs (used e.g. by reana-client's bravado validation) in sync with what
    the source component actually generates -- and it is a manual,
    ``--publish``-gated, local-dev-only step that nothing in CI invokes or
    otherwise verifies. A missed or failed copy is currently silent or
    near-silent, which is exactly the mechanism that once let a bundled spec
    drift out of sync undetected (a bool/string field mismatch that only
    surfaced as a runtime bravado validation error). Until this has real CI
    enforcement, at least make every failure-to-sync loud so a developer
    running this locally cannot miss it.
    """
    if component == "reana-server":
        file = "reana_server.json"
    elif component == "reana-workflow-controller":
        file = "reana_workflow_controller.json"
    elif component == "reana-job-controller":
        file = "reana_job_controller.json"
    if os.environ.get("REANA_SRCDIR"):
        reana_srcdir = os.environ.get("REANA_SRCDIR")
    else:
        reana_srcdir = os.path.join("..")
    reana_commons_specs_path = os.path.join(
        reana_srcdir, "reana-commons", "reana_commons", "openapi_specifications"
    )
    if not os.path.exists(reana_commons_specs_path):
        click.echo(
            click.style(
                "WARNING: could not find a reana-commons checkout at "
                f"{reana_commons_specs_path!r} (set REANA_SRCDIR if it is "
                "elsewhere). The bundled OpenAPI spec in reana-commons was "
                "NOT updated and may now be out of sync with this component.",
                fg="red",
            )
        )
        return
    if not os.path.isfile(output_path):
        click.echo(
            click.style(
                f"WARNING: {output_path!r} does not exist; nothing to copy "
                "to reana-commons. Its bundled OpenAPI spec was NOT updated.",
                fg="red",
            )
        )
        return
    try:
        shutil.copy(output_path, os.path.join(reana_commons_specs_path, file))
        # copy openapi specs file as well to docs
        shutil.copy(output_path, os.path.join("docs", "openapi.json"))
    except Exception as e:
        click.echo(
            click.style(
                "WARNING: could not copy openapi specifications to "
                f"reana-commons; its bundled spec was NOT updated: {e}",
                fg="red",
            )
        )


def get_workflow_status_change_verb(status: str) -> str:
    """Give the correct verb conjugation depending on status tense.

    :param status: String which represents the status the workflow changed to.
    """
    if status in ("finished", "failed"):
        return "has"
    if status in ("created", "stopped", "queued", "deleted"):
        return "has been"
    if status in ("running", "pending"):
        return "is"
    raise ValueError(f"Unrecognised status {status}")


def build_progress_message(
    total=None, running=None, finished=None, failed=None, cached=None
):
    """Build the progress message with correct formatting."""
    progress_message = {}
    if total:
        progress_message["total"] = total
    if running:
        progress_message["running"] = running
    if finished:
        progress_message["finished"] = finished
    if failed:
        progress_message["failed"] = failed
    if cached:
        progress_message["cached"] = cached
    return progress_message


def build_caching_info_message(
    job_spec, job_id, workflow_workspace, workflow_json, result_path
):
    """Build the caching info message with correct formatting."""
    caching_info_message = {
        "job_spec": job_spec,
        "job_id": job_id,
        "workflow_workspace": workflow_workspace,
        "workflow_json": workflow_json,
        "result_path": result_path,
    }
    return caching_info_message


def run_command(cmd, display=True, return_output=False, stderr_output=False):
    """Run given command on shell in the current directory.

    Exit in case of troubles.

    :param cmd: shell command to run
    :param display: should we display command to run?
    :param return_output: shall the output of the command be returned?
    :type cmd: str
    :type display: bool
    :type return_output: bool
    """
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    if display:
        click.secho("[{0}] ".format(now), bold=True, nl=False, fg="green")
        click.secho("{0}".format(cmd), bold=True)
    try:
        if return_output:
            stderr_flag_val = subprocess.STDOUT if stderr_output else None
            result = subprocess.check_output(cmd, stderr=stderr_flag_val, shell=True)
            return result.decode().rstrip("\r\n")
        else:
            subprocess.check_call(cmd, shell=True)
    except subprocess.CalledProcessError as err:
        if display:
            click.secho("[{0}] ".format(now), bold=True, nl=False, fg="green")
            click.secho("{0}".format(err), bold=True, fg="red")
        if stderr_output:
            sys.exit(err.output.decode())
        sys.exit(err.returncode)


def remove_upper_level_references(path):
    """Remove upper than `./` references.

    Collapse separators/up-level references avoiding references to paths
    outside working directory.

    :param path: User provided path to a file or directory.
    :return: Returns the corresponding sanitized path.
    """
    return os.path.normpath("/" + path).lstrip("/")


def is_directory(directory_path, path):
    """Whether the given path matches a directory or not.

    :param directory_path: Directory to check files from.
    :param path: Optional wildcard pattern to use for the check.
    :return: Full path if it is a directory, False if not.
    """
    secure_path = remove_upper_level_references(path)
    full_path = Path(directory_path, secure_path)
    if full_path.is_dir():
        return full_path
    return False


def get_files_recursive_wildcard(directory_path, path):
    """Get file(s) fitting the wildcard from the workspace.

    :param directory_path: Directory to get files from.
    :param path: Wildcard pattern to use for the extraction.
    :return: list of paths sorted by length.
    """
    secure_path = remove_upper_level_references(path)
    # if `secure_path` is a directory, append `/*` to get all the files inside
    if is_directory(directory_path, secure_path):
        _rstrip_path = secure_path.rstrip("/")
        secure_path = "{}/*".format(_rstrip_path)
    posix_dir_prefix = Path(directory_path)
    paths = list(posix_dir_prefix.glob(secure_path))
    # sort paths by length to start with the leaves of the directory tree
    paths.sort(key=lambda path: len(str(path)), reverse=True)
    return paths, posix_dir_prefix


def _get_disk_usage_start_paths(directory, name_filter):
    """Return the workspace paths whose disk usage is reported for a name filter.

    As before, a directory stands for the entries inside of it, a pattern ending
    with ``**`` selects directories, including the one it starts from, and the
    matches of each pattern come longest first, in the order of the patterns.
    Paths are matched without following symbolic links.
    """
    start_paths = {}
    for pattern in name_filter:
        secure_path = remove_upper_level_references(pattern)
        if secure_path == "**" or secure_path.endswith("/**"):
            prefix = secure_path[: -len("**")].rstrip("/")
            # The directories matching the pattern and its prefix.
            matches = [
                path
                for path in list(workspace.glob(directory, secure_path))
                + (list(workspace.glob(directory, prefix)) if prefix else [])
                if workspace.is_directory(directory, path)
            ]
            if not prefix:
                matches.append(prefix)
        else:
            if not secure_path or workspace.is_directory(directory, secure_path):
                secure_path = "{}/*".format(secure_path.rstrip("/")).lstrip("/")
            matches = list(workspace.glob(directory, secure_path))
        matches.sort(key=len, reverse=True)
        for path in matches:
            start_paths.setdefault(path, None)
    return list(start_paths)


_DIRECTORY_FLAGS = workspace.READ_SAFE_FLAGS | os.O_DIRECTORY
"""Flags opening a workspace directory without following symbolic links."""

_CHANGED_ENTRY_ERRORS = (FileNotFoundError, NotADirectoryError, REANAWorkspaceError)
"""Errors of workspace entries that disappeared or were replaced by links."""


def _scandir_or_close(directory_fd):
    """List an open directory, closing its descriptor if listing fails."""
    try:
        return os.scandir(directory_fd)
    except BaseException:
        os.close(directory_fd)
        raise


def _open_subdirectory(name, directory_fd):
    """Open a subdirectory, or return None if it was removed or replaced."""
    try:
        return os.open(name, _DIRECTORY_FLAGS, dir_fd=directory_fd)
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError as error:
        if error.errno == errno.ELOOP:
            return None
        raise


class _DiskUsageEntries:
    """Entries already counted, so that every entry counts once."""

    def __init__(self, record_all):
        """Record all entries, or only hard-linked files when ``record_all`` is off.

        A single walk without following links reaches every entry once, except
        hard-linked files; several start paths can reach the same entries.
        """
        self.record_all = record_all
        self.seen = set()

    def is_new(self, entry_stat):
        """Return whether an entry was not counted yet, and record it."""
        if not self.record_all and (
            stat.S_ISDIR(entry_stat.st_mode) or entry_stat.st_nlink < 2
        ):
            return True
        entry_key = (entry_stat.st_dev, entry_stat.st_ino)
        if entry_key in self.seen:
            return False
        self.seen.add(entry_key)
        return True


def _iter_directory_disk_usage(root_fd, relative_path, root_size, summarize, seen):
    """Yield the disk usage of an open directory and of its content.

    Directories are walked depth first through descriptors, and reported after
    their content.
    """
    # Each frame holds a directory descriptor, its remaining entries, its
    # path, and its size so far.
    stack = [[root_fd, _scandir_or_close(root_fd), relative_path, root_size]]
    try:
        while stack:
            frame = stack[-1]
            directory_fd, entries, path, size = frame
            entry = next(entries, None)
            if entry is None:
                stack.pop()
                entries.close()
                os.close(directory_fd)
                if not summarize or not stack:
                    yield path, size
                if stack:
                    stack[-1][3] += size
                continue
            try:
                entry_stat = entry.stat(follow_symlinks=False)
            except FileNotFoundError:
                continue
            if not seen.is_new(entry_stat):
                continue
            entry_path = os.path.join(path, entry.name)
            entry_size = entry_stat.st_blocks * 512
            if not stat.S_ISDIR(entry_stat.st_mode):
                frame[3] += entry_size
                if not summarize:
                    yield entry_path, entry_size
                continue
            child_fd = _open_subdirectory(entry.name, directory_fd)
            if child_fd is not None:
                stack.append(
                    [child_fd, _scandir_or_close(child_fd), entry_path, entry_size]
                )
    finally:
        for directory_fd, entries, _, _ in stack:
            entries.close()
            os.close(directory_fd)


def _iter_disk_usage(directory, relative_path, summarize, seen):
    """Yield the disk usage of a workspace entry and of its content, like ``du``.

    Entries are opened relative to their parent directory without following
    symbolic links, which count as links. Sizes are allocated bytes. Entries
    that disappear or are replaced by links meanwhile are skipped; a missing
    workspace raises ``REANAMissingWorkspaceError``.

    :return: Pairs of workspace-relative path and size in bytes, directories
        after their content; only the entry itself when ``summarize`` is set.
    """
    if not relative_path:
        try:
            root_fd = os.open(directory, _DIRECTORY_FLAGS)
        except FileNotFoundError:
            raise REANAMissingWorkspaceError("Directory does not exist.")
        try:
            entry_stat = os.fstat(root_fd)
        except BaseException:
            os.close(root_fd)
            raise
        seen.is_new(entry_stat)
        yield from _iter_directory_disk_usage(
            root_fd, relative_path, entry_stat.st_blocks * 512, summarize, seen
        )
        return
    try:
        entry_stat = workspace.lstat(directory, relative_path)
    except _CHANGED_ENTRY_ERRORS:
        return
    if not seen.is_new(entry_stat):
        return
    if not stat.S_ISDIR(entry_stat.st_mode):
        yield relative_path, entry_stat.st_blocks * 512
        return
    try:
        root_fd = workspace.open_fd(directory, relative_path, _DIRECTORY_FLAGS)
    except _CHANGED_ENTRY_ERRORS:
        return
    except OSError as error:
        if error.errno == errno.ELOOP:
            return
        raise
    yield from _iter_directory_disk_usage(
        root_fd, relative_path, entry_stat.st_blocks * 512, summarize, seen
    )


def _iter_workspace_disk_usage(directory, summarize, name_filter):
    """Yield the disk usage of a workspace, or of the paths matching a name filter."""
    start_paths = (
        _get_disk_usage_start_paths(directory, name_filter) if name_filter else [""]
    )
    seen = _DiskUsageEntries(record_all=len(start_paths) > 1)
    for start_path in start_paths:
        yield from _iter_disk_usage(directory, start_path, summarize, seen)


def get_disk_usage_info_paths(absolute_path, command, name_filter):
    """Retrieve the paths and sizes for disk usage information.

    Deprecated: use :func:`get_disk_usage`. Disk usage is no longer computed by
    running ``command``, which is only checked for the ``-s`` option of ``du``.

    :param absolute_path: System path to reana filesystem.
    :param command: Command that used to get the disk usage.
    :param name_filter: Name filter parameters if any.

    :return: List alternating sizes and absolute paths, as ``du`` printed them.
    """
    disk_usage_info = []
    for relative_path, size in _iter_workspace_disk_usage(
        absolute_path, "-s" in command, name_filter
    ):
        path = (
            os.path.join(absolute_path, relative_path)
            if relative_path
            else absolute_path
        )
        disk_usage_info += [str(size), path]
    return disk_usage_info


def get_disk_usage(
    directory, summarize=False, search=None, to_human_readable_units=None
):
    """Retrieve directory disk usage information.

    The sizes are the allocated bytes that ``du --block-size=1`` reports. The
    workspace is walked without following symbolic links.

    :param directory: Disk usage directory.
    :param summarize: Displays a total size of a directory.
    :param search: Filter parameters to show only files that match certain filtering.
    :param to_human_readable_units: Callback to transform bytes to human
        readable units.

    :return: List of dicts with file name and size.
    """
    try:
        os.stat(directory)
    except (FileNotFoundError, NotADirectoryError):
        raise REANAMissingWorkspaceError("Directory does not exist.")

    name_filter = None
    size_filter = None
    if search:
        search = json.loads(search)
        name_filter = search.get("name")
        size_filter = search.get("size")

    filesizes = []
    for relative_path, size in _iter_workspace_disk_usage(
        directory, summarize, name_filter
    ):
        # Names are relative to the workspace, starting with a slash.
        file_data = {
            "name": "/" + relative_path if relative_path else "",
            "size": {"raw": size},
        }
        if to_human_readable_units:
            file_data["size"]["human_readable"] = to_human_readable_units(size)
        if size_filter:
            if str(size) in size_filter:
                filesizes.append(file_data)
        else:
            filesizes.append(file_data)
    return filesizes


def format_cmd(cmd):
    """Return command in a valid format."""
    if isinstance(cmd, str):
        cmd = [cmd]
    elif not isinstance(cmd, list):
        raise ValueError(
            "Command should be a list or a string and not {}".format(type(cmd))
        )
    return cmd


def check_connection_to_job_controller(port=5000):
    """Check connection from workflow engine to job controller."""
    url = "http://localhost:{}/jobs".format(port)
    retry_counter = 0
    while retry_counter < 5:
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                break
        except Exception:
            pass
        time.sleep(REANA_JOB_CONTROLLER_CONNECTION_CHECK_SLEEP)
        retry_counter += 1
    else:
        logging.error("Job controller is not reachable.", exc_info=True)


def build_unique_component_name(component_type, id=None):
    """Use REANA component type and id build a human readable component name.

    :param component_type: One of
        ``reana_commons.config.REANA_COMPONENT_TYPES``.
    :param id: Unique identifier, if not specified a new UUID4 is created.

    :return: String representing the component name, i.e. reana-run-job-123456.
    """
    if component_type not in REANA_COMPONENT_TYPES:
        raise ValueError(
            "{} not valid component type.\nChoose one of: {}".format(
                component_type, REANA_COMPONENT_TYPES
            )
        )

    return REANA_COMPONENT_NAMING_SCHEME.format(
        prefix=REANA_COMPONENT_PREFIX,
        component_type=component_type,
        id=id or str(uuid.uuid4()),
    )


def get_trimmed_workflow_id(workflow_id: str, trim_level: int) -> str:
    """Trim the given workflow id and return it. For a workflow with id '9eef9a08-5629-420d-8e97-29d498d88e20' with trim level 4, it returns '9eef9a08'."""
    return str(workflow_id).rsplit("-", trim_level)[0]


def get_dask_component_name(
    workflow_id: str, name_type: str, dashboard_service_namespace: str = "default"
) -> str:
    """Generate the name of a Dask-related component of a workflow.

    The Kubernetes objects are named after the Dask cluster,
    ``<prefix>-run-dask-<id>``, like the other runtime objects of the
    workflow. ``<id>`` is the beginning of the workflow UUID, so the names
    are not guaranteed to be unique; the database service name is not a
    Kubernetes object.
    """
    trimmed_workflow_id = get_trimmed_workflow_id(str(workflow_id), 4)
    cluster = f"{REANA_COMPONENT_PREFIX}-run-dask-{trimmed_workflow_id}"
    name_map = {
        "cluster": cluster,
        "autoscaler": f"{cluster}-autoscaler",
        "dashboard_ingress": f"{cluster}-dashboard",
        "dashboard_service": f"{cluster}-scheduler",
        "dashboard_service_uri": f"{cluster}-scheduler.{dashboard_service_namespace}.svc.cluster.local:8786",
        "dashboard_ingress_middleware": f"{cluster}-dashboard-replacepath",
        "database_model_service": f"dask-service-{trimmed_workflow_id}",
    }
    if name_type not in name_map:
        raise ValueError(
            f"Invalid name type: '{name_type}'. Valid types are: {', '.join(name_map.keys())}."
        )
    return name_map[name_type]


def get_usage_percentage(usage: int, limit: int) -> str:
    """Usage percentage."""
    if limit == 0:
        return ""
    return "{:.0%}".format(usage / limit)


def get_quota_resource_usage(
    resource: Dict, human_readable_or_raw: str
) -> Tuple[str, Optional[str]]:
    """Return quota resource usage and health.

    :param resource: Dict representing quota resource obtained from get_quota_usage()
    :param human_readable_or_raw: One of ("human_readable", "raw")

    :return: Tuple containing quota resource usage string and resource health.
        i.e. ("1 MiB out of 10 MiB used (10%)", "healthy")

    """
    usage = resource.get("usage")
    limit = resource.get("limit")
    limit_str = ""
    health = None
    if limit and limit.get("raw", 0) > 0:
        health = resource.get("health")
        percentage = get_usage_percentage(usage.get("raw"), limit.get("raw"))
        limit_str = f"out of {limit.get(human_readable_or_raw)} used ({percentage})"
    else:
        limit_str = "used"
    return f"{usage[human_readable_or_raw]} {limit_str}", health
