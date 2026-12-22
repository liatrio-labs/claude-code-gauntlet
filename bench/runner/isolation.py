"""Confine a review to its own files and tools.

A review runs untrusted code with permissions skipped, on an operator's machine. Its agents also
search outside the repository for library source, so an open disk exposes the operator's files,
the answer keys and other reviews' results. The operating system enforces the limit, because it
then covers every tool and every process a tool starts.
"""

import os
import shutil
import sys
from pathlib import Path

__all__ = [
    "ISOLATION_ENV",
    "OPT_OUT",
    "IsolationError",
    "confine",
    "isolation_mode",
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

# Later rules win. Metadata stays readable so paths and links still resolve.
_PROFILE = """(version 1)
(allow default)
(deny file-read-data file-write* (subpath (param "OPERATOR")) (subpath "/Volumes"))
(allow file-read-data {readable})
(deny file-read-data (subpath (param "BENCH")))
(allow file-read-data (subpath (param "HARNESS")))
(allow file-read-data file-write* {writable})
(deny file-read-data {hidden})
"""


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


def confine(cmd, env, *, plugin, run_dir, mirrors):
    """The command that runs ``cmd`` with no MCP tool and no file outside this review.

    ``run_dir`` is writable, along with the isolated home, the login and the git mirrors behind
    the worktree. ``plugin`` is readable except for its bench folder, which holds the answer keys; the harness code
    beside them stays readable for the pinned `gh` stand-in.
    """
    cmd = _deny_mcp(cmd)
    if isolation_mode(os.environ) == "open":
        return cmd
    operator = Path.home().resolve()
    binary = Path(shutil.which(cmd[0], path=env.get("PATH")) or cmd[0])
    readable = [binary.parent, binary.resolve().parent, Path(plugin)]
    # The pinned `gh` stand-in runs under the harness's own interpreter.
    readable += [Path(sys.prefix), Path(sys.base_prefix)]
    readable += [operator / name for name in _RUNTIMES]
    if env.get("GH_CONFIG_DIR"):
        readable.append(Path(env["GH_CONFIG_DIR"]))
    writable = [
        Path(run_dir),
        Path(mirrors),
        Path(env["HOME"]),
        Path(env["CLAUDE_CONFIG_DIR"]),
        operator / "Library" / "Keychains",
    ]
    params = {
        "OPERATOR": operator,
        "BENCH": Path(plugin).resolve() / "bench",
        "HARNESS": Path(__file__).resolve().parent,
    }

    def rules(prefix, paths):
        names = [f"{prefix}{index}" for index in range(len(paths))]
        params.update(zip(names, (path.resolve() for path in paths), strict=True))
        return " ".join(f'(subpath (param "{name}"))' for name in names)

    profile = _PROFILE.format(
        readable=rules("R", readable),
        writable=rules("W", writable),
        # A scored run keeps the answer keys beside its reviews.
        hidden=rules("H", [Path(run_dir) / "scores", Path(plugin) / ".env"]),
    )
    defines = [
        arg for name, value in params.items() for arg in ("-D", f"{name}={value}")
    ]
    return [SANDBOX, *defines, "-p", profile, *cmd]
