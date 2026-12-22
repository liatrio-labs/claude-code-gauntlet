"""Answer the plugin's ``gh`` calls for a pull request pinned to an old commit.

GitHub serves the pull request as its author left it, so a reviewer of an earlier commit
would be told a different head, and could read the review comments that name the bugs.
``install`` puts this file ahead of the real ``gh`` for one review. It answers the calls
the plugin makes from the pinned commit and refuses and records every other one.
"""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import TypedDict


class Refused(Exception):
    pass


class Pull(TypedDict):
    """What ``install`` writes for the stand-in ``gh`` to answer from."""

    owner: str
    repo: str
    pr_number: int
    head_sha: str
    base_sha: str
    base_ref: str
    url: str
    title: str
    body: str
    worktree: str


def install(bin_dir: Path, pull: Pull) -> None:
    """Write a ``gh`` that serves ``pull``."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    data = bin_dir / "pull.json"
    data.write_text(json.dumps(pull), encoding="utf-8")
    gh = bin_dir / "gh"
    command = shlex.join([sys.executable, "-I", str(Path(__file__).resolve())])
    gh.write_text(
        f'#!/bin/sh\nexec {command} {shlex.quote(str(data))} "$@"\n', encoding="utf-8"
    )
    gh.chmod(0o755)


def isolate(env: dict[str, str], bin_dir: Path) -> None:
    """Point a review's environment at the installed ``gh`` and at no GitHub login."""
    login = bin_dir / "no-login"
    login.mkdir(parents=True, exist_ok=True)
    env["PATH"] = os.pathsep.join([str(bin_dir), env.get("PATH", os.defpath)])
    env["GH_CONFIG_DIR"] = str(login)
    for name in ("GH_TOKEN", "GITHUB_TOKEN"):
        env.pop(name, None)


_DESCRIPTION_QUERY = """
query($owner: String!, $repo: String!, $number: Int!, $head: GitObjectID!) {
  repository(owner: $owner, name: $repo) {
    object(oid: $head) { ... on Commit { committedDate } }
    pullRequest(number: $number) {
      title body createdAt
      userContentEdits(first: 100) { nodes { editedAt diff } }
      timelineItems(first: 100, itemTypes: [RENAMED_TITLE_EVENT]) {
        nodes { ... on RenamedTitleEvent { createdAt previousTitle } }
      }
    }
  }
}"""
# Authors often finish a description just after they open the pull request.
_SETTLING_TIME = timedelta(hours=1)


def _time(text: str) -> datetime:
    return datetime.fromisoformat(text[:19])


def _as_reviewed(pull: dict, committed: str) -> dict[str, str]:
    """The title and description as they stood when the commit was up for review.

    A later one can say what a reviewer found and how it was fixed. GitHub lists edits
    newest first, each with the whole text it left, or null once that text is deleted. When
    no text from that time is left the description is empty, because a later text could be a
    leak. It lists renames oldest first, each with the title it replaced.
    """
    until = max(_time(pull["createdAt"]), _time(committed)) + _SETTLING_TIME
    edits = pull["userContentEdits"]["nodes"]
    texts = (
        e["diff"]
        for e in edits
        if e["diff"] is not None and _time(e["editedAt"]) <= until
    )
    titles = (
        e["previousTitle"]
        for e in pull["timelineItems"]["nodes"]
        if _time(e["createdAt"]) > until
    )
    return {
        "title": next(titles, pull["title"]),
        "body": next(texts, "") if edits else pull["body"] or "",
    }


def fetch_description(pr: dict) -> dict[str, str]:
    """The title and description, which GitHub keeps when the commits move on."""
    fields = (("owner", "owner"), ("repo", "repo"), ("head", "head_sha"))
    out = subprocess.run(
        [
            "gh",
            "api",
            "graphql",
            "-f",
            f"query={_DESCRIPTION_QUERY}",
            *(part for name, key in fields for part in ("-f", f"{name}={pr[key]}")),
            "-F",
            f"number={pr['pr_number']}",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    found = json.loads(out.stdout)["data"]["repository"]
    return _as_reviewed(found["pullRequest"], found["object"]["committedDate"])


def description(pr: dict) -> dict[str, str]:
    """The title and description. GitHub has none for a change a set's builder made."""
    if pr["checkout"] == "built":
        recorded: dict[str, str] = pr["description"]
        return recorded
    return fetch_description(pr)


def _git_diff(pull: Pull, *options: str) -> str:
    return subprocess.run(
        ["git", "diff", *options, f"{pull['base_sha']}...{pull['head_sha']}"],
        cwd=pull["worktree"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="surrogateescape",
        check=True,
    ).stdout


def _options(args: list[str], allowed: dict[str, bool]) -> tuple[list[str], dict]:
    """Split ``args`` into positionals and options; ``allowed`` says which take a value."""
    positional, options = [], {}
    rest = iter(args)
    for arg in rest:
        if not arg.startswith("-"):
            positional.append(arg)
            continue
        name, has_value, value = arg.partition("=")
        if name not in allowed or (has_value and not allowed[name]):
            raise Refused
        if allowed[name] and not has_value:
            try:
                value = next(rest)
            except StopIteration:
                raise Refused from None
        options[name] = value
    return positional, options


def _expect(pull: Pull, number: list[str], repo: str | None) -> None:
    slug = f"{pull['owner']}/{pull['repo']}"
    if number not in ([], [str(pull["pr_number"])], [pull["url"]]):
        raise Refused
    if repo not in (None, slug, f"github.com/{slug}"):
        raise Refused


def answer(pull: Pull, args: list[str]) -> str:
    if args[:2] == ["pr", "view"]:
        number, options = _options(args[2:], {"--json": True, "--repo": True})
        _expect(pull, number, options.get("--repo"))
        fields = {
            "number": pull["pr_number"],
            "title": pull["title"],
            "body": pull["body"],
            "url": pull["url"],
            "state": "OPEN",
            "isDraft": False,
            "headRefOid": pull["head_sha"],
            "baseRefOid": pull["base_sha"],
            "baseRefName": pull["base_ref"],
        }
        wanted = options.get("--json", "").split(",")
        if set(wanted) - set(fields):
            raise Refused
        return json.dumps({name: fields[name] for name in wanted}) + "\n"
    if args[:2] == ["pr", "diff"]:
        number, options = _options(args[2:], {"--repo": True, "--name-only": False})
        _expect(pull, number, options.get("--repo"))
        return _git_diff(pull, *(["--name-only"] if "--name-only" in options else []))
    if args[:1] == ["api"]:
        path, options = _options(
            args[1:],
            {"--paginate": False, "--jq": True, "--hostname": True, "-H": True},
        )
        if options.get("--hostname", "github.com") != "github.com" or len(path) != 1:
            raise Refused
        base = "repos/{owner}/{repo}/pulls/{pr_number}".format(**pull)
        if options.get("-H") == "Accept: application/vnd.github.v3.diff":
            if path != [base]:
                raise Refused
            return _git_diff(pull)
        if "-H" in options:
            raise Refused
        call = path[0].partition("?")[0], options.get("--jq")
        if call == (base, None):
            return (
                json.dumps(
                    {
                        "number": pull["pr_number"],
                        "title": pull["title"],
                        "body": pull["body"],
                        "html_url": pull["url"],
                        "state": "open",
                        "merged": False,
                        "draft": False,
                        "head": {"sha": pull["head_sha"]},
                        "base": {"sha": pull["base_sha"], "ref": pull["base_ref"]},
                    }
                )
                + "\n"
            )
        if call == (f"{base}/files", ".[].filename | @json"):
            names = _git_diff(pull, "--name-only", "-z").split("\0")
            return "".join(json.dumps(name) + "\n" for name in names if name)
        if call == (base, None):
            refs = {
                "head": {"sha": pull["head_sha"]},
                "base": {"sha": pull["base_sha"]},
            }
            return json.dumps(refs) + "\n"
        if call == (f"{base}/reviews", None):
            return "[]\n"
    raise Refused


def main(argv: list[str]) -> int:
    data, *args = argv
    try:
        text = answer(json.loads(Path(data).read_text(encoding="utf-8")), args)
    except Refused:
        with Path(data).with_name("refused.log").open("a", encoding="utf-8") as log:
            log.write(shlex.join(args) + "\n")
        print("gh: not available for a pinned pull request", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(text.encode("utf-8", "surrogateescape"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
