"""Resolve validated forge head and URL fields without shell JSON tooling."""

import argparse
import json
import os
from typing import TypedDict, cast

from gauntlet.cli import CliError, Command, Parser
from gauntlet.forge import Platform, PullView, parse_pull_ref
from gauntlet.fs import confined
from gauntlet.pr_files import fetch_pull
from gauntlet.pr_identity import PrIdentityWire, resolve


class DescriptionSnapshot(TypedDict):
    head_sha_full: str
    target: PrIdentityWire
    body: str


def snapshot_url(target: PrIdentityWire) -> str:
    route = "pull" if target["platform"] == "github" else "-/merge_requests"
    return f"{target['web_origin']}/{target['owner']}/{target['repo']}/{route}/{target['pr_number']}"


def load_snapshot(path: str, root: str) -> DescriptionSnapshot:
    try:
        if not confined(path, root):
            raise ValueError("unconfined snapshot")
        with open(path, encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data, dict) or set(data) != {
            "head_sha_full",
            "target",
            "body",
        }:
            raise ValueError("invalid snapshot shape")
        target = data["target"]
        if not isinstance(target, dict) or target.get("platform") not in (
            "github",
            "gitlab",
        ):
            raise ValueError("invalid target")
        canonical = resolve(
            target["platform"],
            snapshot_url(cast(PrIdentityWire, target)),
            data["head_sha_full"],
        )
        if (
            target != canonical
            or type(target["pr_number"]) is not int
            or not isinstance(data["body"], str)
        ):
            raise ValueError("invalid snapshot fields")
        data["body"].encode("utf-8")
        return cast(DescriptionSnapshot, data)
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        UnicodeError,
        RecursionError,
        CliError,
    ):
        raise CliError(
            "missing, malformed or unconfined description snapshot", 2
        ) from None


def _location(platform: Platform, view: PullView) -> tuple[str, str, PrIdentityWire]:
    sha, url = view.head_sha, view.url
    if sha is None or url is None:
        raise CliError("forge view must contain a head SHA and URL", 2)
    if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in url):
        raise CliError("forge URL must not contain whitespace or controls", 2)
    return sha, url, resolve(platform, url, sha)


def describe(platform: Platform, pr: str, view: PullView) -> DescriptionSnapshot:
    """Validate a fetched PR/MR as the one selected, with its description."""
    try:
        sha, _, target = _location(platform, view)
        if target["pr_number"] != _number(platform, pr):
            raise CliError("description target does not match selected PR/MR", 2)
        if view.body is None:
            raise ValueError("invalid description")
        view.body.encode("utf-8")
    except (CliError, ValueError, UnicodeError):
        raise CliError("cannot capture validated PR/MR description", 2) from None
    return {"head_sha_full": sha, "target": target, "body": view.body}


def save_snapshot(
    path: str, root: str, data: DescriptionSnapshot
) -> DescriptionSnapshot:
    """Create the snapshot, or return the one an earlier run already created."""
    serialized = json.dumps(data, ensure_ascii=True) + "\n"
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "x", encoding="utf-8", newline="") as stream:
            stream.write(serialized)
    except FileExistsError:
        return load_snapshot(path, root)
    except OSError:
        raise CliError("cannot create description snapshot", 2) from None
    return data


def _number(platform: Platform, pr: str) -> int:
    try:
        ref = parse_pull_ref(platform, pr)
    except ValueError as exc:
        raise CliError(str(exc), 2) from exc
    return ref if isinstance(ref, int) else ref.number


def _handle(args: argparse.Namespace) -> int:
    number = _number(args.platform, args.pr)
    path = args.snapshot_destination
    if path:
        path = os.path.join(args.output_dir, path)
        if not confined(path, args.output_dir):
            raise CliError("description snapshot must stay beneath output directory", 2)
        if os.path.lexists(path):
            data = load_snapshot(path, args.output_dir)
        else:
            try:
                view = fetch_pull(args.platform, args.pr)
            except CliError:
                # The forge's own words can carry the author's text.
                raise CliError(
                    "cannot capture validated PR/MR description", 2
                ) from None
            data = save_snapshot(
                path, args.output_dir, describe(args.platform, args.pr, view)
            )
        if (
            data["target"]["platform"] != args.platform
            or data["target"]["pr_number"] != number
        ):
            raise CliError("description snapshot target mismatch", 2)
        sha, url = data["head_sha_full"], snapshot_url(data["target"])
    else:
        sha, url, _ = _location(args.platform, fetch_pull(args.platform, args.pr))
    print(f"head_sha={sha}\npr_url={url}")
    return 0


parser = Parser(prog="pr_status", description=__doc__)
parser.add_argument("--platform", choices=("github", "gitlab"), required=True)
parser.add_argument("--pr", required=True, help="PR/MR number or full URL")
parser.add_argument("--snapshot-destination")
parser.add_argument("--output-dir", default=".")
CLI = Command(parser=parser, main=_handle)
