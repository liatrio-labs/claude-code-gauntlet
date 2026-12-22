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
import subprocess
import sys
from pathlib import Path

__all__ = [
    "ISOLATION_ENV",
    "OPT_OUT",
    "IsolationError",
    "confine",
    "isolation_mode",
    "own_objects",
    "project_slug",
]

SANDBOX = "/usr/bin/sandbox-exec"
OPT_OUT = "BENCH_ALLOW_OPEN_DISK"
# A subscription login brings its claude.ai connectors into headless sessions.
ISOLATION_ENV = {"ENABLE_CLAUDEAI_MCP_SERVERS": "false"}
_MCP_TOOLS = "mcp__*"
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
(allow file-read-data file-write* {writable}
  (require-all (regex (param "TMP_FILES")) (vnode-type REGULAR-FILE)))
(deny file-read-data file-write* {hidden})
(deny file-write-unlink {roots} {kept} (literal (param "CONFIG_LINK")))
(deny file-write* (literal (param "KEYCHAIN_LINK")))
(deny network-outbound (subpath (param "OPERATOR")) {sockets})
(deny appleevent-send)
(deny lsopen)
(deny process-exec {launchers})
"""
# A container daemon or an SSH agent would act for the review with the operator's rights.
_SOCKETS = '(literal "/private/var/run/docker.sock") (regex #"^/private/tmp/com[.]apple[.]launchd")'
_LAUNCHERS = (
    "/bin/launchctl",
    "/usr/bin/open",
    "/usr/bin/osascript",
    "/usr/bin/crontab",
    "/usr/bin/at",
)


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


def project_slug(worktree):
    """The folder name Claude Code files a working directory's sessions under."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(Path(worktree).resolve()))


def confine(cmd, env, *, plugin, worktree, work, mirrors, hidden=()):
    """The command that runs ``cmd`` with no MCP tool and no file outside this review.

    ``worktree`` is where it runs, and ``work`` lists the other folders it writes, beside its
    isolated home and login. The git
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
    scratch = Path(f"/private/tmp/claude-{os.getuid()}")
    roots = [Path(path) for path in (worktree, *work)]
    own_scratch = scratch / project_slug(worktree)
    for path in (*roots, own_scratch):
        if path.is_symlink():
            raise IsolationError(
                f"{path} is a link, so a review could aim it anywhere."
            )
    writable = [
        *roots,
        own_scratch,
        Path(env["HOME"]),
        Path(env["CLAUDE_CONFIG_DIR"]),
    ]
    keychains = Path(env["HOME"]) / "Library" / "Keychains"
    if keychains.is_symlink():
        # A borrowed login lives there, and Claude Code saves its refreshed token back.
        writable.append(operator / "Library" / "Keychains")
    params = {
        "OPERATOR": operator,
        "HARNESS": Path(__file__).resolve().parent,
        # Other sessions keep scratch folders here. Claude Code's own loose files stay usable.
        "TMP": scratch,
        "TMP_FILES": f"^{scratch}/[^/]+$",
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
        mirrors=rules("M", [mirrors]),
        writable=rules("W", writable),
        hidden=rules("H", [*hidden, plugin / ".env"]),
        # A renamed folder would leave these path rules behind.
        roots=rules("D", roots).replace("(subpath", "(literal"),
        kept=rules("K", [home, home / "Library", env["CLAUDE_CONFIG_DIR"]]).replace(
            "(subpath", "(literal"
        ),
        sockets=_SOCKETS,
        launchers=" ".join(f'(literal "{path}")' for path in _LAUNCHERS),
    )
    defines = [
        arg for name, value in params.items() for arg in ("-D", f"{name}={value}")
    ]
    return [SANDBOX, *defines, "-p", profile, *cmd]
