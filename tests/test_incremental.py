"""Incremental diff input refusals at the command boundary."""

import json

import pytest
from gauntlet.incremental import incremental_diff

from tests.support.git_diff import git, init_git_repo


@pytest.mark.parametrize(
    "since,files,error",
    [
        ("HEAD", [], "--since must be a 40-character lowercase hex commit id"),
        ("a" * 40, {}, "--files must contain a JSON array of path strings"),
        ("a" * 40, [""], "--files paths must be non-empty and contain no NUL"),
    ],
)
def test_incremental_diff_refuses_invalid_input(since, files, error, tmp_path, invoke):
    path = tmp_path / "files.json"
    path.write_text(json.dumps(files), encoding="utf-8")
    result = invoke(
        "incremental_diff", ["--files", str(path), "--since", since], tmp_path
    )
    assert result.returncode == 2
    assert result.stdout == b""
    assert result.stderr == f"incremental_diff: {error}\n".encode()


def test_incremental_diff_reports_git_failure(tmp_path, invoke):
    path = tmp_path / "files.json"
    path.write_text('["file"]', encoding="utf-8")
    result = invoke(
        "incremental_diff", ["--files", str(path), "--since", "a" * 40], tmp_path
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr.startswith(b"incremental_diff: git diff failed (exit ")
    assert len(result.stderr.splitlines()) == 1


def test_incremental_diff_takes_a_path_literally(tmp_path, monkeypatch):
    init_git_repo(tmp_path, monkeypatch)
    for name in ("app[1].txt", "app1.txt"):
        (tmp_path / name).write_bytes(b"old\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "base")
    since = git(tmp_path, "rev-parse", "HEAD")
    for name in ("app[1].txt", "app1.txt"):
        (tmp_path / name).write_bytes(b"new \xff\n")
    git(tmp_path, "commit", "-qam", "change")
    monkeypatch.chdir(tmp_path)
    diff = incremental_diff(["app[1].txt"], since)
    assert diff.count(b"diff --git") == 1
    assert b"app[1].txt" in diff
    assert b"+new \xff" in diff
