"""Confine a review to its own files and tools.

A review runs untrusted code with permissions skipped, on an operator's machine. Its agents also
search outside the repository for library source, so an open disk exposes the operator's files,
the answer keys and other reviews' results. The operating system enforces the limit, because it
then covers every tool and every process a tool starts. It stops an agent that wanders and a
hostile build script. It is not a boundary for code written to attack this harness.
"""

import os
import re
import shutil
import signal
import subprocess
import sys
from contextlib import suppress
from itertools import chain
from pathlib import Path

__all__ = [
    "AGENT_POINTERS",
    "ISOLATION_ENV",
    "OAUTH_TOKEN_VAR",
    "OPT_OUT",
    "OUTRANKING_CREDENTIAL_VARS",
    "IsolationError",
    "confine",
    "isolation_mode",
    "own_objects",
    "settle",
]

SANDBOX = "/usr/bin/sandbox-exec"
OPT_OUT = "BENCH_ALLOW_OPEN_DISK"
# A subscription login brings its claude.ai connectors into headless sessions.
ISOLATION_ENV = {"ENABLE_CLAUDEAI_MCP_SERVERS": "false"}
_MCP_TOOLS = "mcp__*"
# Each names a process of the operator's that would act for whoever connects.
AGENT_POINTERS = ("SSH_AUTH_SOCK", "SSH_AGENT_PID", "TMUX", "TMUX_PANE")
# Claude Code tries these in order, then an ``apiKeyHelper``, the OAuth token and the keychain login.
# One left in a subscription run's environment would bill elsewhere without a word.
OUTRANKING_CREDENTIAL_VARS = (
    "CLAUDE_CODE_USE_BEDROCK",
    "CLAUDE_CODE_USE_VERTEX",
    "CLAUDE_CODE_USE_FOUNDRY",
    "ANTHROPIC_AUTH_TOKEN",
    "ANTHROPIC_API_KEY",
)
OAUTH_TOKEN_VAR = "CLAUDE_CODE_OAUTH_TOKEN"
# Language runtimes and their shims, which agents run and read for library behaviour.
_RUNTIMES = (
    ".local/share/uv",
    ".local/share/mise",
    ".config/mise",
    ".pyenv",
    ".rbenv",
    ".nvm",
    "go/pkg/mod",
)

# Later rules win. Metadata stays readable so paths and links still resolve. The denied programs
# and events would have another process, outside the sandbox, do the work.
_PROFILE = """(version 1)
(allow default)
(deny file-write*)
(allow file-write* (subpath "/dev") (subpath "/private/tmp") (subpath "/private/var/folders"))
(deny file-read-data file-write*
  (subpath (param "OPERATOR")) (subpath "/Volumes") (subpath (param "TMP")))
(allow file-read-data {readable})
(deny file-read-data {closed})
(allow file-read-data (subpath (param "HARNESS")) {mirrors})
(allow file-read-data file-write* {writable} {login_keychain})
(deny file-read-data file-write* {hidden})
(deny file-write-unlink {roots} {kept} (literal (param "CONFIG_LINK")))
(deny file-write* (literal (param "KEYCHAIN_LINK")) {steering})
(deny network-outbound (remote unix-socket))
(allow network-outbound (literal "/private/var/run/mDNSResponder"))
(deny job-creation)
(deny appleevent-send)
(deny lsopen)
(deny process-exec {launchers})
"""
_LAUNCHERS = (
    "/bin/launchctl",
    "/usr/bin/open",
    "/usr/bin/osascript",
    "/usr/bin/crontab",
    "/usr/bin/at",
)


# Claude Code reads these at startup, so one review's edit would steer the next.
_STEERS_LOGIN = (
    "([^/]*settings[^/]*[.]json|CLAUDE[^/]*[.]md"
    "|(agents|commands|hooks|rules|output-styles|skills|plugins)(/|$))"
)
# All a review may write in the home that later reviews share: a tool may run anything else there.
_HOME_SCRATCH = ("tmp", ".cache", ".local/state", "Library/Caches")


class IsolationError(RuntimeError):
    """This machine cannot confine a review."""


def isolation_mode(base_env):
    """``sandbox`` or ``open``; raises where neither the sandbox nor the opt-out applies."""
    if sys.platform == "darwin" and Path(SANDBOX).exists():
        return "sandbox"
    if base_env.get(OPT_OUT) == "1":
        return "open"
    raise IsolationError(
        f"reviews are confined with {SANDBOX}, which this machine lacks. On a disposable "
        f"machine that holds nothing private, set {OPT_OUT}=1 to run without it."
    )


def _deny_mcp(cmd):
    """No tool servers: neither a connector's tools nor a server an earlier review registered."""
    if "--strict-mcp-config" not in cmd:
        cmd = [cmd[0], "--strict-mcp-config", *cmd[1:]]
    if "--disallowedTools" in cmd:
        at = cmd.index("--disallowedTools") + 1
        return [*cmd[:at], f"{cmd[at]},{_MCP_TOOLS}", *cmd[at + 1 :]]
    return [cmd[0], "--disallowedTools", _MCP_TOOLS, *cmd[1:]]


def own_objects(env, worktree, folder):
    """Point the review's git at an object folder of its own.

    The mirrors leave file contents out until git asks for them, and a read-only mirror cannot
    keep what an old revision needs. New objects go to ``folder`` and the mirror stays a source.
    """
    if isolation_mode(os.environ) == "open":
        return
    found = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-path", "objects"],
        cwd=worktree,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if found.returncode:
        return
    Path(folder).mkdir(parents=True, exist_ok=True)
    env["GIT_OBJECT_DIRECTORY"] = str(Path(folder).resolve())
    env["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = found.stdout.strip()


def _any_case(pattern):
    """``pattern`` for a disk that ignores case, which the sandbox's own matching does not."""
    return re.sub(r"[A-Za-z]", lambda m: f"[{m[0].lower()}{m[0].upper()}]", pattern)


def settle(proc, *folders, keep=()):
    """End what a review left running, then clear the way for the harness's own writes.

    The harness works unconfined in ``folders``, so a link would take its writes elsewhere and a
    pipe would block its reads.
    """
    with suppress(OSError):
        os.killpg(proc.pid, signal.SIGKILL)
    keep = {Path(path).resolve() for path in keep}
    walks = (os.walk(Path(folder).resolve()) for folder in folders)
    for parent, inner, files in chain.from_iterable(walks):
        inner[:] = [name for name in inner if Path(parent, name) not in keep]
        for name in (*inner, *files):
            path = Path(parent, name)
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                path.unlink(missing_ok=True)


def confine(cmd, env, *, plugin, work, mirrors, hidden=()):
    """The command that runs ``cmd`` with no MCP tool and no file outside this review.

    ``work`` lists the folders the review writes, beside its login and its home's scratch. The git
    ``mirrors`` behind the worktree are read-only, because the harness runs git in them later.
    ``plugin`` is readable except for its bench folder and history, which hold the answer keys;
    the harness code stays readable for the pinned `gh` stand-in. ``hidden`` closes files inside
    ``work``.
    """
    cmd = _deny_mcp(cmd)
    if isolation_mode(os.environ) == "open":
        return cmd
    operator = Path.home().resolve()
    home = Path(env["HOME"]).resolve()
    plugin = Path(plugin).resolve()
    binary = Path(shutil.which(cmd[0], path=env.get("PATH")) or cmd[0])
    readable = [binary.parent, binary.resolve().parent, plugin]
    # The pinned `gh` stand-in runs under the harness's own interpreter.
    readable += [Path(sys.prefix), Path(sys.base_prefix)]
    readable += [operator / name for name in _RUNTIMES]
    if env.get("GH_CONFIG_DIR"):
        readable.append(Path(env["GH_CONFIG_DIR"]))
    roots = [Path(path) for path in work]
    scratch = [home / name for name in _HOME_SCRATCH]
    for path in (*roots, *scratch, *(path.parent for path in scratch)):
        if path.is_symlink():
            raise IsolationError(
                f"{path} is a link, so a review could aim it anywhere."
            )
    for path in scratch:
        path.mkdir(parents=True, exist_ok=True)
    writable = [*roots, *scratch, Path(env["CLAUDE_CONFIG_DIR"])]
    keychains = Path(env["HOME"]) / "Library" / "Keychains"
    login_keychain = ""
    signs_in = not any(map(env.get, (*OUTRANKING_CREDENTIAL_VARS, OAUTH_TOKEN_VAR)))
    if keychains.is_symlink() and signs_in:
        # A borrowed login lives there, and Claude Code saves its refreshed token back. The
        # system writes that through lock and temporary files beside it.
        login_keychain = '(regex (param "LOGIN_KEYCHAIN"))'
    config = Path(env["CLAUDE_CONFIG_DIR"]).resolve()
    params = {
        "STEERS_LOGIN": f"^{re.escape(str(config))}/{_any_case(_STEERS_LOGIN)}",
        "LOGIN_KEYCHAIN": f"^{re.escape(str(operator))}/Library/Keychains/([.]fl|login[.]keychain-db)",
        "OPERATOR": operator,
        "HARNESS": Path(__file__).resolve().parent,
        # Other sessions keep scratch files here; the review gets its own through the env.
        "TMP": Path(f"/private/tmp/claude-{os.getuid()}"),
        # The next review's grants follow these two links, so no review may replace them.
        "CONFIG_LINK": home / "config",
        "KEYCHAIN_LINK": home / "Library" / "Keychains",
    }

    def rules(prefix, paths):
        names = [f"{prefix}{index}" for index in range(len(paths))]
        params.update(zip(names, (Path(p).resolve() for p in paths), strict=True))
        return " ".join(f'(subpath (param "{name}"))' for name in names)

    profile = _PROFILE.format(
        readable=rules("R", readable),
        closed=rules("C", [plugin / n for n in ("bench", ".git", ".claude", ".env")]),
        mirrors=rules("M", [mirrors, home]),
        writable=rules("W", writable),
        hidden=rules("H", [*hidden, plugin / ".env"]),
        # A renamed folder would leave these path rules behind.
        roots=rules("D", roots).replace("(subpath", "(literal"),
        kept=rules("K", [home, *scratch, env["CLAUDE_CONFIG_DIR"]]).replace(
            "(subpath", "(literal"
        ),
        login_keychain=login_keychain,
        steering='(regex (param "STEERS_LOGIN"))',
        launchers=" ".join(f'(literal "{path}")' for path in _LAUNCHERS),
    )
    defines = [
        arg for name, value in params.items() for arg in ("-D", f"{name}={value}")
    ]
    return [SANDBOX, *defines, "-p", profile, *cmd]
