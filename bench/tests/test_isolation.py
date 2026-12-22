"""What a confined review can and cannot reach, tried through the real sandbox."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from bench.runner import invoke, isolation

SANDBOX = "/usr/bin/sandbox-exec"
macos = pytest.mark.skipif(
    sys.platform != "darwin" or not Path(SANDBOX).exists(), reason="needs sandbox-exec"
)


@pytest.fixture
def machine(tmp_path, monkeypatch):
    """An operator's home holding private files, the plugin and two runs."""
    home = tmp_path / "operator"
    bench = home / "repo" / "bench"
    run = bench / "workspace" / "runs" / "mine"
    files = {
        "private": home / "Documents" / "tax.txt",
        "icloud": home / "Library" / "Mobile Documents" / "note.txt",
        "answers": bench / "golden" / "answers.json",
        "other_run": run.parent / "other" / "findings.json",
        "scores": run / "scores" / "golden-context.json",
        "manifest": run / "run.json",
        "history": home / "repo" / ".git" / "packed-refs",
        "hidden": run / "pr-1" / "source.json",
        "keys": bench / ".env",
        "source": run / "pr-1" / "worktree" / "a.py",
        "plugin": home / "repo" / "workflows" / "pipeline.js",
        "mirror": bench / "workspace" / "mirrors" / "HEAD",
        "login": home / "login" / ".claude.json",
        "runtime": home / ".local/share/uv/python/os.py",
    }
    for path in files.values():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("content", encoding="utf-8")
    monkeypatch.setattr(Path, "home", lambda: home)
    monkeypatch.setattr(isolation, "SANDBOX", SANDBOX)
    monkeypatch.delenv(isolation.OPT_OUT)
    env = {
        "PATH": "/usr/bin:/bin",
        "HOME": str(bench / "workspace" / "claude-home"),
        "CLAUDE_CONFIG_DIR": str(home / "login"),
    }

    def attempt(*cmd):
        confined = isolation.confine(
            list(cmd),
            env,
            plugin=home / "repo",
            worktree=run / "pr-1" / "worktree",
            work=[run / "pr-1"],
            mirrors=bench / "workspace" / "mirrors",
            hidden=[files["hidden"]],
        )
        at = confined.index("--disallowedTools")
        del confined[at : at + 2]
        return subprocess.run(confined, env=env, capture_output=True).returncode == 0

    attempt.env = env
    return files, attempt


@macos
@pytest.mark.parametrize(
    "name",
    [
        "private",
        "icloud",
        "answers",
        "history",
        "other_run",
        "scores",
        "keys",
        "hidden",
    ],
)
def test_a_review_cannot_read_what_is_not_its_own(machine, name):
    files, attempt = machine
    assert not attempt("cat", str(files[name]))


@macos
@pytest.mark.parametrize("name", ["source", "plugin", "mirror", "login", "runtime"])
def test_a_review_reads_what_it_works_from(machine, name):
    files, attempt = machine
    assert attempt("cat", str(files[name]))


@macos
def test_a_review_writes_only_inside_its_run(machine):
    files, attempt = machine
    assert attempt("touch", str(files["source"].with_name("new.txt")))
    assert not attempt("touch", str(files["private"].with_name("new.txt")))
    for name in ("plugin", "mirror", "manifest", "scores"):
        assert not attempt("touch", str(files[name].with_name("new.txt")))
    assert not attempt("touch", "/Users/Shared/bench-sandbox-test")


@macos
@pytest.mark.parametrize(
    "launcher", [("launchctl", "version"), ("osascript", "-e", "1"), ("crontab", "-l")]
)
def test_a_review_cannot_hand_work_to_a_process_outside(machine, launcher):
    _, attempt = machine
    assert not attempt(*launcher)


@macos
def test_a_review_uses_only_its_own_scratch_folder(machine):
    files, attempt = machine
    scratch = Path(f"/private/tmp/claude-{os.getuid()}")
    mine = scratch / isolation.project_slug(files["source"].parent)
    other = scratch / f"{mine.name}-other"
    other.mkdir(parents=True)
    try:
        assert attempt("mkdir", "-p", str(mine / "tasks"))
        assert not attempt("touch", str(other / "note"))
        assert not attempt("ls", str(other))
        assert not attempt("mv", str(other), str(mine / "taken"))
        assert not attempt("ln", "-s", "/", str(scratch / f"{mine.name}-link"))
        loose = scratch / f"{mine.name}.json"
        assert attempt("touch", str(loose))
        loose.unlink()
        assert not attempt("ls", str(scratch))
    finally:
        shutil.rmtree(mine, ignore_errors=True)
        shutil.rmtree(other)


@macos
def test_the_pinned_gh_stand_in_runs_inside(machine):
    _, attempt = machine
    assert attempt(sys.executable, "-c", "import json")
    assert attempt("cat", str(Path(isolation.__file__).with_name("pinned_gh.py")))


@macos
def test_a_review_cannot_move_its_folder_out_from_under_the_rules(machine, tmp_path):
    files, attempt = machine
    assert not attempt("mv", str(files["hidden"].parent), str(tmp_path / "moved"))


@macos
def test_a_review_cannot_replace_the_links_the_next_review_trusts(machine):
    files, attempt = machine
    home = files["answers"].parents[1] / "workspace" / "claude-home"
    (home / "Library").mkdir(parents=True)
    (home / "config").symlink_to(files["login"].parent)
    assert not attempt("rm", str(home / "config"))
    for folder in (home, home / "Library", files["login"].parent):
        assert not attempt("mv", str(folder), str(folder.with_name("moved")))
    target = str(files["private"].parent)
    assert not attempt("ln", "-s", target, str(home / "Library" / "Keychains"))
    assert attempt("touch", str(home / "Library" / "state"))


@macos
def test_a_work_folder_that_is_a_link_is_refused(machine, tmp_path):
    files, attempt = machine
    folder = files["hidden"].parent
    folder.rename(tmp_path / "elsewhere")
    folder.symlink_to(files["private"].parent)
    with pytest.raises(isolation.IsolationError, match="link"):
        attempt("true")


@macos
def test_a_review_reads_history_its_mirror_never_fetched(machine, git_repo, tmp_path):
    files, attempt = machine
    source, git = git_repo
    (source / "a.py").write_text("old\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-qm", "old")
    (source / "a.py").write_text("new\n", encoding="utf-8")
    git("commit", "-qam", "new")
    git("config", "uploadpack.allowFilter", "true")
    git("config", "uploadpack.allowAnySHA1InWant", "true")
    mirror = files["mirror"].parent / "x.git"
    worktree = files["source"].parent
    clone = ["git", "clone", "-q", "--bare", "--filter=blob:none", f"file://{source}"]
    subprocess.run([*clone, str(mirror)], check=True)
    files["source"].unlink()
    add = ["git", "-C", str(mirror), "worktree", "add", "-q", "--detach", str(worktree)]
    subprocess.run(add, check=True)
    show = ("git", "-C", str(worktree), "show", "HEAD~1:a.py")
    assert not attempt(*show)
    isolation.own_objects(attempt.env, worktree, files["hidden"].parent / "objects")
    assert attempt(*show)


def test_a_machine_without_the_sandbox_needs_the_opt_out():
    assert isolation.isolation_mode({isolation.OPT_OUT: "1"}) == "open"
    with pytest.raises(isolation.IsolationError, match=isolation.OPT_OUT):
        isolation.isolation_mode({})


def test_every_review_starts_without_connectors_or_mcp_tools(tmp_path):
    pr = {"owner": "o", "repo": "r", "pr_number": 1}
    env = invoke.build_env(pr, tmp_path / "ws" / "runs" / "r", {"PATH": "/usr/bin"})
    assert env["ENABLE_CLAUDEAI_MCP_SERVERS"] == "false"

    def confined(*args):
        return isolation.confine(
            ["claude", *args],
            env,
            plugin=tmp_path,
            worktree=tmp_path,
            work=[tmp_path],
            mirrors=tmp_path,
        )

    assert confined("-p")[1:3] == ["--disallowedTools", "mcp__*"]
    assert confined("--disallowedTools", "Write", "-p")[1:3] == [
        "--disallowedTools",
        "Write,mcp__*",
    ]
