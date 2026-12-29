# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2018, 2019, 2020, 2021, 2023, 2024, 2025, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""REANA-Commons utilities testing."""

import os
import json
import shutil
import subprocess
import sys
import time
from hashlib import md5

import pytest

from reana_commons.errors import REANAMissingWorkspaceError
from reana_commons.utils import (
    get_disk_usage,
    get_disk_usage_info_paths,
    calculate_file_access_time,
    calculate_hash_of_dir,
    calculate_job_input_hash,
    click_table_printer,
    copy_openapi_specs,
    format_cmd,
    get_workflow_status_change_verb,
    get_dask_component_name,
    get_trimmed_workflow_id,
)


def test_click_table_printer(capsys):
    """Test click_table_printer."""
    headers = ["header_one"]
    sample_data = [["very_very_long_row_one"], ["very_very_long_row_two"]]
    click_table_printer(headers, [], sample_data)
    out, err = capsys.readouterr()
    assert (
        out
        == "HEADER_ONE            \nvery_very_long_row_one"
        + "\nvery_very_long_row_two\n"
    )


def test_click_table_printer_filter(capsys):
    """Test click_table_printer with filter."""
    headers = ["header_one", "header_two"]
    sample_data = [
        ["very_very_long_row_one", "second_column"],
        ["very_very_long_row_two", "second_column"],
    ]
    click_table_printer(headers, [headers[1]], sample_data)
    out, err = capsys.readouterr()
    assert out == "HEADER_TWO   \nsecond_column\nsecond_column\n"


def test_click_table_printer_filter_wrong_header(capsys):
    """Test click_table_printer with filter when header is non existing."""
    headers = ["header_one", "header_two"]
    sample_data = [
        ["very_very_long_row_one", "second_column"],
        ["very_very_long_row_two", "second_column"],
    ]
    click_table_printer(headers, ["badheader"], sample_data)
    out, err = capsys.readouterr()
    assert out == "\n\n\n"


def test_calculate_hash_of_dir(sample_workflow_workspace):  # noqa: F811
    """Test calculate_hash_of_dir."""
    non_existing_dir_hash = calculate_hash_of_dir("a/b/c")
    assert non_existing_dir_hash == -1

    from reana_commons.testing import TEST_WORKSPACE_DIR

    test_workspace_path = TEST_WORKSPACE_DIR

    sample_workflow_workspace_path = next(sample_workflow_workspace("sample"))
    shutil.rmtree(sample_workflow_workspace_path)
    shutil.copytree(test_workspace_path, sample_workflow_workspace_path)
    dir_hash = calculate_hash_of_dir(sample_workflow_workspace_path)
    assert dir_hash == "cb2669b4d7651aa717b6952fce85575f"
    include_only_path = os.path.join(
        sample_workflow_workspace_path, "code", "worldpopulation.ipynb"
    )
    hash_of_single_file = calculate_hash_of_dir(
        sample_workflow_workspace_path, [include_only_path]
    )
    assert hash_of_single_file == "18ce945e21ab4db472525abe1e0f8080"
    empty_dir_hash = calculate_hash_of_dir(sample_workflow_workspace_path, [])
    md5_hash = md5()
    assert empty_dir_hash == md5_hash.hexdigest()
    shutil.rmtree(sample_workflow_workspace_path)


def test_calculate_job_input_hash():
    """Test calculate_job_input_hash."""
    job_spec_1 = {"workflow_workspace": "test"}
    workflow_json = {}
    job_spec_2 = {}
    assert calculate_job_input_hash(
        job_spec_1, workflow_json
    ) == calculate_job_input_hash(job_spec_2, workflow_json)


def test_calculate_file_access_time(tmp_path):
    """Test calculate_file_access_time."""
    before_writing_files = time.time() - 1
    tmp_path.joinpath("a.txt").write_text("content of a")
    tmp_path.joinpath("subdir").mkdir()
    tmp_path.joinpath("subdir", "b.txt").write_text("content of b")
    tmp_path.joinpath("c.txt").symlink_to("a.txt")
    tmp_path.joinpath("another_subdir").mkdir()
    after_writing_files = time.time() + 1

    access_times = calculate_file_access_time(str(tmp_path))

    assert len(access_times) == 2
    assert str(tmp_path / "a.txt") in access_times
    assert str(tmp_path / "subdir" / "b.txt") in access_times
    for access_time in access_times.values():
        assert before_writing_files <= access_time <= after_writing_files


def test_format_cmd():
    """Test format_cmd."""
    test_cmd = "ls -l"
    test_cmd_fail = 12
    assert isinstance(format_cmd(test_cmd), list)
    with pytest.raises(ValueError):
        format_cmd(test_cmd_fail)


@pytest.mark.parametrize(
    "status,verb",
    [
        ("created", "has been"),
        ("running", "is"),
        ("finished", "has"),
        ("failed", "has"),
        ("deleted", "has been"),
        ("stopped", "has been"),
        ("queued", "has been"),
        ("pending", "is"),
    ],
)
def test_get_workflow_status_change_verb(status, verb):
    """Test get_workflow_status_change_verb."""
    assert get_workflow_status_change_verb(status) == verb


def test_get_workflow_status_change_verb_invalid():
    """Test get_workflow_status_change_verb with an invalid status."""
    with pytest.raises(ValueError, match="invalid"):
        get_workflow_status_change_verb("invalid")


@pytest.mark.parametrize(
    "workflow_id, trim_level, expected",
    [
        ("9eef9a08-5629-420d-8e97-29d498d88e20", 4, "9eef9a08"),
        ("9eef9a08-5629-420d-8e97-29d498d88e20", 3, "9eef9a08-5629"),
        ("9eef9a08-5629-420d-8e97-29d498d88e20", 2, "9eef9a08-5629-420d"),
        ("9eef9a08-5629-420d-8e97-29d498d88e20", 1, "9eef9a08-5629-420d-8e97"),
        (
            "9eef9a08-5629-420d-8e97-29d498d88e20",
            0,
            "9eef9a08-5629-420d-8e97-29d498d88e20",
        ),
    ],
)
def test_get_trimmed_workflow_id(workflow_id, trim_level, expected):
    """Test get_trimmed_workflow_id function with several different inputs."""
    assert get_trimmed_workflow_id(workflow_id, trim_level) == expected


@pytest.mark.parametrize(
    "name_type, expected",
    [
        ("cluster", "{prefix}-run-dask-9eef9a08"),
        ("autoscaler", "{prefix}-run-dask-9eef9a08-autoscaler"),
        ("dashboard_ingress", "{prefix}-run-dask-9eef9a08-dashboard"),
        (
            "dashboard_ingress_middleware",
            "{prefix}-run-dask-9eef9a08-dashboard-replacepath",
        ),
        ("dashboard_service", "{prefix}-run-dask-9eef9a08-scheduler"),
        (
            "dashboard_service_uri",
            "{prefix}-run-dask-9eef9a08-scheduler.runtime.svc.cluster.local:8786",
        ),
        ("database_model_service", "dask-service-9eef9a08"),
    ],
)
@pytest.mark.parametrize("prefix", ["reana", "worker-lab"])
def test_get_dask_component_name(monkeypatch, prefix, name_type, expected):
    """Test that Dask objects are named after the cluster and the prefix."""
    monkeypatch.setattr("reana_commons.utils.REANA_COMPONENT_PREFIX", prefix)
    name = get_dask_component_name(
        "9eef9a08-5629-420d-8e97-29d498d88e20", name_type, "runtime"
    )
    assert name == expected.format(prefix=prefix)


def test_get_dask_component_name_rejects_unknown_type():
    """Test that an unknown Dask name type is refused."""
    with pytest.raises(ValueError):
        get_dask_component_name("9eef9a08-5629-420d-8e97-29d498d88e20", "pod")


def test_copy_openapi_specs_warns_loudly_when_no_sibling_checkout(
    tmp_path, monkeypatch, capsys
):
    """A missing reana-commons checkout must not fail silently."""
    monkeypatch.setenv("REANA_SRCDIR", str(tmp_path / "does-not-exist"))
    output_path = tmp_path / "reana_server.json"
    output_path.write_text("{}")

    copy_openapi_specs(str(output_path), "reana-server")

    assert "WARNING" in capsys.readouterr().out


def test_copy_openapi_specs_warns_loudly_when_output_missing(
    tmp_path, monkeypatch, capsys
):
    """A missing generated spec file must not fail silently."""
    commons_specs_dir = (
        tmp_path / "reana-commons" / "reana_commons" / "openapi_specifications"
    )
    commons_specs_dir.mkdir(parents=True)
    monkeypatch.setenv("REANA_SRCDIR", str(tmp_path))

    copy_openapi_specs(str(tmp_path / "does-not-exist.json"), "reana-server")

    assert "WARNING" in capsys.readouterr().out


def test_copy_openapi_specs_copies_when_both_paths_exist(tmp_path, monkeypatch, capsys):
    """The happy path still copies the spec to reana-commons and docs/."""
    commons_specs_dir = (
        tmp_path / "reana-commons" / "reana_commons" / "openapi_specifications"
    )
    commons_specs_dir.mkdir(parents=True)
    monkeypatch.setenv("REANA_SRCDIR", str(tmp_path))
    output_path = tmp_path / "reana_server.json"
    output_path.write_text('{"spec": true}')
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    monkeypatch.chdir(tmp_path)

    copy_openapi_specs(str(output_path), "reana-server")

    assert "WARNING" not in capsys.readouterr().out
    assert (commons_specs_dir / "reana_server.json").read_text() == '{"spec": true}'
    assert (docs_dir / "openapi.json").read_text() == '{"spec": true}'


@pytest.fixture
def disk_usage_workspace(tmp_path):
    """A workspace with files, links, a hard link and a FIFO, next to other files."""
    other_user = tmp_path / "users" / "other-user"
    other_user.mkdir(parents=True)
    (other_user / "other-file.txt").write_text("o" * 5000)
    workspace = tmp_path / "workspace"
    (workspace / "sub" / "deep").mkdir(parents=True)
    (workspace / "a.txt").write_text("a" * 10)
    (workspace / "sub" / "b.txt").write_text("b" * 5000)
    (workspace / "sub" / "deep" / "c.dat").write_bytes(b"c" * 10000)
    os.link(str(workspace / "a.txt"), str(workspace / "sub" / "hard-link.txt"))
    (workspace / "outside-dir").symlink_to(tmp_path / "users")
    (workspace / "outside-file").symlink_to(other_user / "other-file.txt")
    os.mkfifo(str(workspace / "fifo"))
    return str(workspace)


def _du(*paths, summarize=False):
    """Return the GNU ``du`` sizes of the given paths, by path."""
    output = subprocess.check_output(
        ["du", "-s" if summarize else "-a", "--block-size=1", *paths]
    ).decode()
    return {
        path: int(size)
        for size, path in (line.split("\t", 1) for line in output.splitlines())
    }


def _sizes(disk_usage, workspace):
    """Return the sizes reported by ``get_disk_usage()``, by absolute path."""
    return {workspace + entry["name"]: entry["size"]["raw"] for entry in disk_usage}


du_required = pytest.mark.skipif(
    not sys.platform.startswith("linux"), reason="GNU du is needed"
)


@du_required
@pytest.mark.parametrize("summarize", [False, True])
def test_get_disk_usage_matches_du(disk_usage_workspace, summarize):
    """Report the same allocated sizes as ``du``, which does not follow links."""
    disk_usage = get_disk_usage(disk_usage_workspace, summarize=summarize)
    assert _sizes(disk_usage, disk_usage_workspace) == _du(
        disk_usage_workspace, summarize=summarize
    )


@du_required
def test_get_disk_usage_of_a_directory_matches_du(disk_usage_workspace):
    """Report the entries inside a directory given as a name filter, as ``du``."""
    disk_usage = get_disk_usage(
        disk_usage_workspace, search=json.dumps({"name": ["sub"]})
    )
    paths = sorted(
        (
            os.path.join(disk_usage_workspace, "sub", name)
            for name in os.listdir(os.path.join(disk_usage_workspace, "sub"))
        ),
        key=len,
        reverse=True,
    )
    assert _sizes(disk_usage, disk_usage_workspace) == _du(*paths)


@pytest.mark.parametrize(
    "name_filter",
    [["outside-dir"], ["outside-dir/other-user"], ["outside-dir/*"], ["**"], [""]],
)
def test_get_disk_usage_does_not_follow_links(disk_usage_workspace, name_filter):
    """Never report entries outside the workspace through links."""
    disk_usage = get_disk_usage(
        disk_usage_workspace, search=json.dumps({"name": name_filter})
    )
    names = [entry["name"] for entry in disk_usage]
    assert not any("other" in name for name in names)
    assert not any(name.startswith("/outside-dir/") for name in names)


def test_get_disk_usage_reports_links_and_special_files(disk_usage_workspace):
    """Report links and FIFOs as entries, without opening or following them."""
    disk_usage = get_disk_usage(
        disk_usage_workspace,
        search=json.dumps({"name": ["outside-dir", "outside-file", "fifo"]}),
        to_human_readable_units=lambda size: f"{size} B",
    )
    assert sorted(entry["name"] for entry in disk_usage) == [
        "/fifo",
        "/outside-dir",
        "/outside-file",
    ]
    for entry in disk_usage:
        assert entry["size"]["human_readable"] == f"{entry['size']['raw']} B"


def test_get_disk_usage_counts_hard_links_once(disk_usage_workspace):
    """Count a hard-linked file once."""
    names = [entry["name"] for entry in get_disk_usage(disk_usage_workspace)]
    assert ("/a.txt" in names) != ("/sub/hard-link.txt" in names)


def test_get_disk_usage_filters_sizes(disk_usage_workspace):
    """Keep only the entries with the requested sizes."""
    sizes = {
        entry["name"]: entry["size"]["raw"]
        for entry in get_disk_usage(disk_usage_workspace)
    }
    disk_usage = get_disk_usage(
        disk_usage_workspace,
        search=json.dumps({"size": [str(sizes["/sub/deep/c.dat"])]}),
    )
    assert "/sub/deep/c.dat" in [entry["name"] for entry in disk_usage]
    assert all(entry["size"]["raw"] == sizes["/sub/deep/c.dat"] for entry in disk_usage)


def test_get_disk_usage_requires_the_workspace(tmp_path):
    """Report a missing workspace."""
    with pytest.raises(REANAMissingWorkspaceError):
        get_disk_usage(str(tmp_path / "missing"))


@du_required
@pytest.mark.parametrize(
    "name_filter", [["*", "sub/b.txt"], ["sub/b.txt", "*"], ["sub", "*"]]
)
@pytest.mark.parametrize("summarize", [False, True])
def test_get_disk_usage_of_overlapping_filters_matches_du(
    disk_usage_workspace, name_filter, summarize
):
    """Count overlapping matches once, in the order of the patterns, as ``du``."""
    workspace = disk_usage_workspace

    def matches(pattern):
        if pattern == "*":
            names = os.listdir(workspace)
        else:
            directory = os.path.join(workspace, pattern)
            if os.path.isdir(directory) and not os.path.islink(directory):
                names = [os.path.join(pattern, name) for name in os.listdir(directory)]
            else:
                names = [pattern]
        return sorted((os.path.join(workspace, name) for name in names), key=len)[::-1]

    paths = []
    for pattern in name_filter:
        paths += [path for path in matches(pattern) if path not in paths]
    disk_usage = get_disk_usage(
        workspace, summarize=summarize, search=json.dumps({"name": name_filter})
    )
    assert _sizes(disk_usage, workspace) == _du(*paths, summarize=summarize)


@du_required
def test_get_disk_usage_of_double_star_selects_directories(disk_usage_workspace):
    """Select directories, including the starting one, for a trailing ``**``."""
    workspace = disk_usage_workspace
    sub_usage = get_disk_usage(
        workspace, summarize=True, search=json.dumps({"name": ["sub/**"]})
    )
    assert _sizes(sub_usage, workspace) == _du(
        os.path.join(workspace, "sub", "deep"),
        os.path.join(workspace, "sub"),
        summarize=True,
    )
    for pattern in ("*/**", "s*/**"):
        wildcard_usage = get_disk_usage(
            workspace, summarize=True, search=json.dumps({"name": [pattern]})
        )
        assert _sizes(wildcard_usage, workspace) == _sizes(sub_usage, workspace)
    all_usage = get_disk_usage(
        workspace, summarize=True, search=json.dumps({"name": ["**"]})
    )
    assert "" in [entry["name"] for entry in all_usage]
    assert not any(entry["name"].endswith(".txt") for entry in all_usage)


def test_get_disk_usage_reports_a_missing_workspace(tmp_path, monkeypatch):
    """Report a workspace removed meanwhile, and propagate other errors."""
    missing = str(tmp_path / "missing")
    with pytest.raises(REANAMissingWorkspaceError):
        get_disk_usage(missing, summarize=True)

    original_stat = os.stat

    def stat_before_removal(path, *args, **kwargs):
        if path == missing:
            return original_stat(str(tmp_path))
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(os, "stat", stat_before_removal)
    with pytest.raises(REANAMissingWorkspaceError):
        get_disk_usage(missing, summarize=True)
    monkeypatch.setattr(os, "stat", original_stat)

    def unreadable_stat(path, *args, **kwargs):
        if path == str(tmp_path):
            raise PermissionError(13, "Permission denied")
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(os, "stat", unreadable_stat)
    with pytest.raises(PermissionError):
        get_disk_usage(str(tmp_path), summarize=True)
    monkeypatch.setattr(os, "stat", original_stat)

    original_open = os.open

    def unreadable_workspace(path, flags, *args, **kwargs):
        if path == str(tmp_path) and kwargs.get("dir_fd") is None:
            raise PermissionError(13, "Permission denied")
        return original_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(os, "open", unreadable_workspace)
    with pytest.raises(PermissionError):
        get_disk_usage(str(tmp_path), summarize=True)


@pytest.mark.skipif(not os.path.isdir("/proc/self/fd"), reason="Linux /proc needed")
def test_get_disk_usage_closes_directories_on_errors(disk_usage_workspace, monkeypatch):
    """Close every directory descriptor when listing a directory fails."""
    original_scandir = os.scandir
    calls = []

    def failing_scandir(directory_fd):
        calls.append(directory_fd)
        if len(calls) == 2:
            raise OSError(24, "Too many open files")
        return original_scandir(directory_fd)

    descriptors = len(os.listdir("/proc/self/fd"))
    monkeypatch.setattr(os, "scandir", failing_scandir)
    with pytest.raises(OSError, match="Too many open files"):
        get_disk_usage(disk_usage_workspace)
    monkeypatch.setattr(os, "scandir", original_scandir)
    assert len(os.listdir("/proc/self/fd")) == descriptors


@du_required
def test_get_disk_usage_info_paths_keeps_its_interface(disk_usage_workspace):
    """Keep the deprecated helper returning sizes and paths as ``du`` printed."""
    info = get_disk_usage_info_paths(
        disk_usage_workspace, ["du", "-a", "--block-size=1"], None
    )
    assert dict(zip(info[1::2], map(int, info[::2]))) == _du(disk_usage_workspace)
