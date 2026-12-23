"""Resolve PR/MR eligibility before checkout or interactive questions."""

import argparse
from pathlib import PurePosixPath
from typing import Literal, TypedDict, cast

from gauntlet.cli import CliError, Command, Parser, read_stdin_json_object
from gauntlet.forge import Platform, PullState, PullView
from gauntlet.pr_files import FileListing, fetch_pull, list_pr_files

Verdict = Literal["proceed", "stop", "ask_draft"]
Mode = Literal["interactive", "headless"]
DraftPolicy = Literal["review", "skip"]
LOCKFILES = frozenset(
    {
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "Cargo.lock",
        "Gemfile.lock",
        "poetry.lock",
        "composer.lock",
        "go.sum",
        "Pipfile.lock",
        "uv.lock",
        "bun.lockb",
        "bun.lock",
        "mix.lock",
        "pubspec.lock",
        "Podfile.lock",
        "packages.lock.json",
        "gradle.lockfile",
        "flake.lock",
        "npm-shrinkwrap.json",
    }
)


class EligibilityWire(TypedDict):
    verdict: Verdict
    reason: str | None
    state: PullState
    draft: bool


def _verdict(
    state: PullState,
    draft: bool,
    files: FileListing,
    mode: Mode,
    policy: DraftPolicy,
) -> tuple[Verdict, str | None]:
    if state != "open" and mode == "interactive":
        return "stop", "closed"
    if files.complete:
        if not files.paths:
            return "stop", "no changes"
        if all(PurePosixPath(path).name in LOCKFILES for path in files.paths):
            return "stop", "lockfile-only"
    if draft:
        if mode == "interactive":
            return "ask_draft", files.reason
        if policy == "skip":
            return "stop", "draft_policy=skip"
    return "proceed", files.reason


def decide(
    platform: Platform, view: PullView, mode: Mode, policy: DraftPolicy
) -> tuple[EligibilityWire, FileListing]:
    if view.state is None:
        raise CliError("FAILED: unrecognized PR/MR state")
    if view.draft is None:
        raise CliError("FAILED: draft must be a boolean")
    files = list_pr_files(platform, view)
    verdict, reason = _verdict(view.state, view.draft, files, mode, policy)
    return {
        "verdict": verdict,
        "reason": reason,
        "state": view.state,
        "draft": view.draft,
    }, files


def _parser() -> Parser:
    parser = Parser(prog="check_eligibility")
    parser.add_argument("--platform", choices=("github", "gitlab"), required=True)
    parser.add_argument("--pr", required=True, help="PR/MR number or full URL")
    return parser


def _handle(args: argparse.Namespace) -> tuple[EligibilityWire, int]:
    payload = read_stdin_json_object()
    mode = payload.get("mode")
    if mode not in ("interactive", "headless"):
        raise CliError("stdin mode must be interactive or headless", 2)
    resolved = payload.get("resolved")
    if not isinstance(resolved, dict):
        raise CliError("stdin resolved must be an object", 2)
    policy = resolved.get("draft_policy", "review")
    if policy not in ("review", "skip") or (
        mode == "headless" and "draft_policy" not in resolved
    ):
        raise CliError("stdin resolved.draft_policy must be review or skip", 2)
    view = fetch_pull(args.platform, args.pr)
    return decide(args.platform, view, mode, cast(DraftPolicy, policy))[0], 0


CLI = Command(parser=_parser(), main=_handle)
