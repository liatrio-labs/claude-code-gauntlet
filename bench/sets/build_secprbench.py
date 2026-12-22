#!/usr/bin/env python3
"""Build the security bug set, bench/sets/secprbench, on this machine.

    python3 bench/sets/build_secprbench.py

SecPRBench grants no license for its data, so nothing of it is stored in the repository.
This downloads the pinned revision, writes the answer key into files git ignores and puts
the changes in small git mirrors under bench/workspace. It fails unless the answer key and the split
match the ones the repository records. Building again is safe.

A vulnerable change is the real commit that introduced the vulnerability. A repaired change
is the same change on the same parent with the flaw fixed. Both carry the introducing
commit's title and description, so nothing but the code tells them apart.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
from collections import defaultdict
from collections.abc import Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from bench.runner.epochs import SETS_ROOT, read_json  # noqa: E402
from bench.runner.mirrors import built_mirror  # noqa: E402
from bench.sets.builder import (  # noqa: E402
    Item,
    rank,
    split,
    write_golden,
    write_json,
)
from bench.sets.detectable import Spread, table  # noqa: E402

SEED = "secprbench-v1"
OUT = SETS_ROOT / "secprbench"
MIRRORS = REPO_ROOT / "bench/workspace/mirrors"
REVISION = "b05050d1a67d2f45bf9a6a649432ef8d34d7b8d7"
SOURCE = f"https://raw.githubusercontent.com/secprbench/secprbench/{REVISION}/"
CASES = "instances/secprbench.jsonl"
RESULTS = "artifacts/results/results_265_opus55_high.json"
SHA256 = {
    CASES: "0872e9096ed3deb66dfd553685f28bc896dd010b46a1f63967b3b63296df71fe",
    RESULTS: "2b2442ff52b735e6cfb1cd2a784920c2d51c1da214da1b1a6502b52375f90a96",
}
LANGUAGE = {
    "curl": "c",
    "ffmpeg": "c",
    "firefox": "cpp",
    "freetype": "c",
    "openssl": "c",
    "redis": "c",
    "sqlite": "c",
    "v8": "cpp",
    "wasmtime": "rust",
}
# One repaired change for this many vulnerable ones.
VULNERABLE_PER_REPAIRED = 3
# This reviewer has no result for five of the cases.
INCOMPLETE = {"defending"}
# Above every real pull request number, and in an order that does not follow the label.
FIRST_NUMBER = 900001


@dataclass(frozen=True, slots=True, eq=False)
class Change:
    """One pull request of the set: an introducing commit, or its repaired version."""

    project: str
    commit: str
    vulnerable: tuple[dict, ...]
    repaired: dict | None = None

    @property
    def key(self) -> str:
        return f"{self.project}:{self.commit}:{'repaired' if self.repaired else ''}"

    @property
    def slug(self) -> str:
        url: str = self.vulnerable[0]["repo_url"]
        return url.removeprefix("https://github.com/").removesuffix(".git")


def changes(rows: Sequence[dict]) -> list[Change]:
    """Every vulnerable change, and a fixed share of each project's repaired ones.

    Several cases can come from one commit, which is then one change with several bugs. Its
    repaired versions each fix only one of them, so none of those is free of known bugs.
    """
    repaired = {r["case_key"]: r for r in rows if r["task_type"] == "benign"}
    by_commit = defaultdict(list)
    for row in rows:
        if row["task_type"] == "buggy":
            by_commit[row["project"], row["commit_sha"]].append(row)
    found = [Change(p, sha, tuple(own)) for (p, sha), own in by_commit.items()]
    for project in sorted({c.project for c in found}):
        own = [c for c in found if c.project == project]
        single = sorted(
            (c for c in own if len(c.vulnerable) == 1), key=lambda c: rank(SEED, c.key)
        )
        found += [
            Change(
                project, c.commit, c.vulnerable, repaired[c.vulnerable[0]["case_key"]]
            )
            for c in single[: round(len(own) / VULNERABLE_PER_REPAIRED)]
        ]
    return sorted(found, key=lambda c: rank(SEED, c.key))


def golden_text(case: dict) -> str:
    findings = case["ground_truth"]["findings"]
    parts = [findings[0]["title"], *(f["message"] for f in findings)]
    return "\n\n".join(part.strip() for part in parts)


def _comments(change: Change) -> list[dict]:
    if change.repaired:
        return []
    return [
        {
            "comment": golden_text(case),
            "severity": case["ground_truth"]["findings"][0]["severity"].capitalize(),
            "category": "security",
        }
        for case in change.vulnerable
    ]


def _download(name: str) -> bytes:
    path = OUT / "source" / Path(name).name
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(SOURCE + name, timeout=120) as reply:
            path.write_bytes(reply.read())
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != SHA256[name]:
        raise ValueError(f"{path} is not the file of revision {REVISION}; delete it")
    return content


def _git(
    mirror: Path, *args: str, text: str = "", env: dict[str, str] | None = None
) -> str:
    return subprocess.run(
        ["git", "-C", str(mirror), *args],
        input=text.encode("utf-8", "surrogateescape"),
        env={**os.environ, **(env or {})},
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8", "surrogateescape")


def _repair(mirror: Path, change: Change, parent: str) -> str:
    """Commit the repaired version, signed and dated as the introducing commit is."""
    assert change.repaired
    form = "%an%x00%ae%x00%aI%x00%cn%x00%ce%x00%cI%x00%B"
    *who, message = _git(mirror, "log", "-1", f"--format={form}", change.commit).split(
        "\0"
    )
    names = [
        f"GIT_{role}_{part}"
        for role in ("AUTHOR", "COMMITTER")
        for part in ("NAME", "EMAIL", "DATE")
    ]
    with tempfile.TemporaryDirectory() as scratch:
        env = {
            "GIT_INDEX_FILE": f"{scratch}/index",
            **dict(zip(names, who, strict=True)),
        }
        _git(mirror, "read-tree", parent, env=env)
        _git(
            mirror,
            "apply",
            "--cached",
            "--whitespace=nowarn",
            text=change.repaired["full_diff"],
            env=env,
        )
        tree = _git(mirror, "write-tree", "--missing-ok", env=env).strip()
        commit = ("-c", "commit.gpgsign=false", "commit-tree", tree, "-p", parent)
        return _git(mirror, *commit, text=message.rstrip("\n") + "\n", env=env).strip()


def mirror_changes(clone_url: str, own: Sequence[Change], mirrors: Path) -> list[dict]:
    """Put one repository's changes in its mirror; return each one's head and base.

    The mirror is given each change and its parent and no refs, so a reviewer who lists the
    history does not meet the other changes or the fix.
    """
    mirror = built_mirror(clone_url, mirrors)
    mirror.mkdir(parents=True, exist_ok=True)
    _git(mirror, "init", "--bare", "--quiet")
    for name, value in (
        ("remote.origin.url", clone_url),
        ("gc.auto", "0"),
        ("maintenance.auto", "false"),
    ):
        _git(mirror, "config", name, value)
    commits = sorted({c.commit for c in own})
    fetch = ("fetch", "--quiet", "--no-tags", "--depth=2", "--filter=blob:none")
    _git(mirror, *fetch, "origin", *commits)
    (mirror / "FETCH_HEAD").unlink(missing_ok=True)
    pins = []
    for change in own:
        parent = _git(mirror, "rev-parse", f"{change.commit}^1").strip()
        head = _repair(mirror, change, parent) if change.repaired else change.commit
        pins.append({"head_sha": head, "base_sha": parent})
    return pins


def _spread(change: Change, results: dict) -> Spread:
    """The change's bugs each published reviewer found, or its comments on a repaired one."""
    reviewers = sorted({key for _, _, key in results} - INCOMPLETE)
    cases = [case["case_key"] for case in change.vulnerable]
    if change.repaired:
        comments = [
            results[cases[0], "benign", key]["n_findings"] or 0 for key in reviewers
        ]
        return {"bugs": 0, "found": [0] * len(reviewers), "comments": comments}
    found = [
        sum(results[case, "buggy", key]["detected"] for case in cases)
        for key in reviewers
    ]
    return {"bugs": len(cases), "found": found}


def _record(name: str, value: dict) -> None:
    """Write a file the repository holds, or refuse one that differs from it."""
    path = OUT / name
    if path.is_file() and read_json(path) != value:
        raise ValueError(f"the set built here is not the one {path} records")
    write_json(path, value)


def _pins(every: Sequence[Change], mirrors: Path) -> Iterator[tuple[Change, dict]]:
    by_repo = defaultdict(list)
    for change in every:
        by_repo[change.vulnerable[0]["repo_url"]].append(change)
    with ThreadPoolExecutor() as pool:
        work = {
            pool.submit(mirror_changes, url, own, mirrors): own
            for url, own in by_repo.items()
        }
        for done, own in work.items():
            yield from zip(own, done.result(), strict=True)


def main() -> None:
    every = changes([json.loads(line) for line in _download(CASES).splitlines()])
    records = json.loads(_download(RESULTS))["records"]
    results = {(r["task"], r["task_type"], r["key"]): r for r in records}
    urls = {
        change: f"https://github.com/{change.slug}/pull/{number}"
        for number, change in enumerate(every, FIRST_NUMBER)
    }
    golden = defaultdict(list)
    for change, url in urls.items():
        golden[LANGUAGE[change.project]].append(
            {
                "pr_title": change.vulnerable[0]["pr_title"],
                "url": url,
                "comments": _comments(change),
            }
        )
    items = (
        Item(url, c.slug, LANGUAGE[c.project], len(_comments(c)))
        for c, url in urls.items()
    )
    sides = split(items, SEED, by_known_bugs=True)
    _record("subsets.json", sides)
    golden_sha256 = write_golden(OUT, golden)
    _record(
        "epoch.json",
        {"epoch_id": SEED, "upstream_sha": REVISION, "golden_sha256": golden_sha256},
    )
    spread = {url: _spread(change, results) for change, url in urls.items()}
    write_json(OUT / "reviewer_spread.json", spread)
    shas = {}
    for change, pins in _pins(every, MIRRORS):
        owner, repo = change.slug.split("/")
        case = change.vulnerable[0]
        shas[urls[change]] = {
            "owner": owner,
            "repo": repo,
            "pr_number": int(urls[change].rsplit("/", 1)[1]),
            **pins,
            "base_ref": "main",
            "checkout": "built",
            "description": {
                "title": case["pr_title"],
                "body": case["pr_description"],
            },
        }
    write_json(OUT / "shas.json", shas)
    print("\n".join(table(sides, spread)))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"{error}\n{error.stderr.decode(errors='replace')}")
