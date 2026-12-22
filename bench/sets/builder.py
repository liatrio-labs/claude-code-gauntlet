"""What the borrowed bug sets' builders share: the split, the files and the git mirrors."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from bench.runner.epochs import digest, read_json
from bench.runner.mirrors import built_mirror

REPO_ROOT = Path(__file__).resolve().parents[2]
MIRRORS = REPO_ROOT / "bench/workspace/mirrors"
TUNING_SHARE = 1 / 3


@dataclass(frozen=True, slots=True)
class Item:
    url: str
    repo: str
    language: str
    bugs: int


def rank(seed: str, value: str) -> str:
    return hashlib.sha256(f"{seed}:{value}".encode()).hexdigest()


def _tuning_repos(items: list[Item], seed: str) -> set[str]:
    """The repositories whose pull requests and bugs come closest to TUNING_SHARE.

    A language with one repository goes to the held-out side whole.
    """
    repos = sorted({i.repo for i in items}, key=lambda r: rank(seed, r))
    total = len(items), sum(i.bugs for i in items)

    def miss(chosen: Iterable[str]) -> float:
        picked = set(chosen)
        inside = [i for i in items if i.repo in picked]
        share = len(inside) / total[0], sum(i.bugs for i in inside) / total[1]
        return sum(abs(s - TUNING_SHARE) for s in share)

    options = [c for n in range(1, len(repos)) for c in combinations(repos, n)]
    return set(min(options, key=miss, default=()))


def interleave(groups: Mapping[tuple[str, bool], list[Item]], seed: str) -> list[str]:
    """Order pull requests so that any first N hold each group in proportion."""
    placed = [
        ((index + 0.5) / len(group), rank(seed, item.url), item.url)
        for group in groups.values()
        for index, item in enumerate(
            sorted(group, key=lambda item: rank(seed, item.url))
        )
    ]
    return [url for _, _, url in sorted(placed)]


def split(
    items: Iterable[Item], seed: str, *, by_known_bugs: bool = False
) -> dict[str, list[str]]:
    """Split by repository within each language, so no repository is on both sides.

    ``by_known_bugs`` also keeps the share of pull requests without a known bug even
    along each side.
    """
    items = list(items)
    tuning: set[str] = set()
    for language in {i.language for i in items}:
        tuning |= _tuning_repos([i for i in items if i.language == language], seed)
    sides = {}
    for name, inside in (("tuning", True), ("held-out", False)):
        groups: dict[tuple[str, bool], list[Item]] = defaultdict(list)
        for item in items:
            if (item.repo in tuning) == inside:
                has_bugs = by_known_bugs and item.bugs > 0
                groups[item.language, has_bugs].append(item)
        sides[name] = interleave(groups, seed)
    return sides


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, indent=1, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")


def record(root: Path, name: str, value: dict) -> None:
    """Write a file the repository holds, or refuse one that differs from it."""
    path = root / name
    if path.is_file() and read_json(path) != value:
        raise ValueError(f"the set built here is not the one {path} records")
    write_json(path, value)


def git(
    mirror: Path, *args: str, text: str = "", env: dict[str, str] | None = None
) -> str:
    return subprocess.run(
        ["git", "-C", str(mirror), *args],
        input=text.encode("utf-8", "surrogateescape"),
        env={**os.environ, **(env or {})},
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8", "surrogateescape")


def fetch_commits(clone_url: str, commits: Iterable[str], mirrors: Path) -> Path:
    """The repository's mirror, holding each commit and its parent and no refs.

    A reviewer who lists the history then does not meet the other changes or the fix.
    """
    mirror: Path = built_mirror(clone_url, mirrors)
    mirror.mkdir(parents=True, exist_ok=True)
    git(mirror, "init", "--bare", "--quiet")
    for name, value in (
        ("remote.origin.url", clone_url),
        ("gc.auto", "0"),
        ("maintenance.auto", "false"),
    ):
        git(mirror, "config", name, value)
    fetch = ("fetch", "--quiet", "--no-tags", "--depth=2", "--filter=blob:none")
    git(mirror, *fetch, "origin", *sorted(set(commits)))
    (mirror / "FETCH_HEAD").unlink(missing_ok=True)
    return mirror


def pin(url: str, head: str, base: str, title: str, body: str) -> dict:
    """The ``shas.json`` entry of a change whose commits are in a built mirror."""
    owner, repo, _, number = url.split("/")[-4:]
    return {
        "owner": owner,
        "repo": repo,
        "pr_number": int(number),
        "head_sha": head,
        "base_sha": base,
        "base_ref": "main",
        "checkout": "built",
        "description": {"title": title, "body": body},
    }


def write_golden(root: Path, golden: Mapping[str, list[dict]]) -> str:
    """Write the answer key, one file for each language, and return its digest."""
    for language, rows in golden.items():
        write_json(root / f"golden_comments/{language}.json", rows)
    data = {
        row["url"]: {
            "pr_title": row["pr_title"],
            "original_url": None,
            "source_repo": row["url"].split("/")[4],
            "golden_comments": row["comments"],
            "reviews": [],
        }
        for rows in golden.values()
        for row in rows
    }
    projects = {row["url"]: name for name, rows in golden.items() for row in rows}
    return digest([data, projects])
