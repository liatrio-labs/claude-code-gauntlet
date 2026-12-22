"""What a confined review can and cannot reach, tried through the real sandbox."""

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
        "keys": bench / ".env",
        "source": run / "worktree" / "a.py",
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
            run_dir=run,
            mirrors=bench / "workspace" / "mirrors",
        )
        at = confined.index("--disallowedTools")
        del confined[at : at + 2]
        return subprocess.run(confined, env=env, capture_output=True).returncode == 0

    return files, attempt


@macos
@pytest.mark.parametrize(
    "name", ["private", "icloud", "answers", "other_run", "scores", "keys"]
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
    assert not attempt("touch", str(files["plugin"].with_name("new.txt")))


@macos
def test_the_pinned_gh_stand_in_runs_inside(machine):
    _, attempt = machine
    assert attempt(sys.executable, "-c", "import json")
    assert attempt("cat", str(Path(isolation.__file__).with_name("pinned_gh.py")))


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
            ["claude", *args], env, plugin=tmp_path, run_dir=tmp_path, mirrors=tmp_path
        )

    assert confined("-p")[1:3] == ["--disallowedTools", "mcp__*"]
    assert confined("--disallowedTools", "Write", "-p")[1:3] == [
        "--disallowedTools",
        "Write,mcp__*",
    ]
