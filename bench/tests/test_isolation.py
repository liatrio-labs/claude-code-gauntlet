"""What a confined review can and cannot reach, tried through the real sandbox."""

import os
import socket
import subprocess
import sys
import tempfile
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
            work=[run / "pr-1"],
            mirrors=bench / "workspace" / "mirrors",
            hidden=[files["hidden"]],
        )
        at = confined.index("--disallowedTools")
        del confined[at : at + 2]
        confined.remove("--strict-mcp-config")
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
@pytest.mark.parametrize(
    "name",
    [
        "settings.json",
        "remote-settings.json",
        "CLAUDE.md",
        "skills/a.md",
        "agents",
        "Agents",
    ],
)
def test_a_review_leaves_nothing_that_steers_the_next(machine, name):
    files, attempt = machine
    login = files["login"].parent
    (login / "skills").mkdir()
    assert not attempt("touch", str(login / name))
    assert attempt("touch", str(login / "history.jsonl"))


@macos
def test_a_review_writes_only_scratch_folders_in_the_shared_home(machine):
    _, attempt = machine
    home = Path(attempt.env["HOME"])
    assert not attempt("touch", str(home / ".zshenv"))
    assert not attempt("mkdir", str(home / "Library" / "Python"))
    assert not attempt("mv", str(home / "tmp"), str(home / ".cache" / "moved"))
    assert attempt("touch", str(home / "tmp" / "note"))
    (home / ".gitconfig").write_text("[user]", encoding="utf-8")
    assert attempt("cat", str(home / ".gitconfig"))


@macos
def test_a_review_cannot_link_to_a_file_it_may_not_write(machine):
    files, attempt = machine
    assert not attempt("ln", str(files["private"]), str(files["hidden"].with_name("x")))


def test_the_harness_clears_what_a_review_left_in_its_way(tmp_path):
    target = tmp_path / "outside.txt"
    target.write_text("mine", encoding="utf-8")
    review = tmp_path / "pr-1"
    kept = review / "worktree" / "link"
    output = tmp_path / "output"
    planted = [review / "raw.txt", review / "workflows" / "wf_1.json", output / "a.md"]
    for link in (kept, *planted):
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(target)
    alias = tmp_path / "alias"
    alias.symlink_to(tmp_path)
    os.mkfifo(output / "pipe")
    left = subprocess.Popen(["/bin/sleep", "60"], start_new_session=True)
    isolation.settle(left, alias / "pr-1", output, keep=[review / "worktree"])
    assert left.wait(timeout=10) < 0
    assert not (output / "pipe").exists()
    assert kept.is_symlink()
    assert not any(link.is_symlink() for link in planted)
    assert target.read_text(encoding="utf-8") == "mine"


@macos
def test_a_review_reaches_no_process_outside_through_a_local_socket(machine):
    files, attempt = machine
    connect = "import socket, sys; socket.socket(socket.AF_UNIX).connect(sys.argv[1])"
    with tempfile.TemporaryDirectory(dir="/private/tmp") as folder:
        path = f"{folder}/server"
        with socket.socket(socket.AF_UNIX) as server:
            server.bind(path)
            server.listen()
            reach = [sys.executable, "-c", connect, path]
            assert subprocess.run(reach, env=attempt.env).returncode == 0
            assert not attempt(*reach)


@macos
@pytest.mark.parametrize(
    "key", [None, "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN"]
)
def test_a_review_opens_the_keychain_file_only_to_sign_in(machine, key):
    files, attempt = machine
    real = files["icloud"].parents[1] / "Keychains"
    real.mkdir()
    for name in ("login.keychain-db", "other.keychain-db"):
        (real / name).write_text("content", encoding="utf-8")
    link = Path(attempt.env["HOME"]) / "Library" / "Keychains"
    link.parent.mkdir(parents=True)
    link.symlink_to(real)
    if key:
        attempt.env[key] = "example"
    assert attempt("cat", str(link / "login.keychain-db")) is (key is None)
    assert attempt("touch", str(real / "login.keychain-db.sb-1")) is (key is None)
    assert not attempt("cat", str(link / "other.keychain-db"))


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
    assert attempt("touch", str(home / "Library" / "Caches" / "state"))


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
            ["claude", *args], env, plugin=tmp_path, work=[tmp_path], mirrors=tmp_path
        )

    assert confined("-p")[1:4] == [
        "--disallowedTools",
        "mcp__*",
        "--strict-mcp-config",
    ]
    assert confined("--disallowedTools", "Write", "-p")[1:4] == [
        "--strict-mcp-config",
        "--disallowedTools",
        "Write,mcp__*",
    ]
