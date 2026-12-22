#!/usr/bin/env python3
"""Build the web security bug set, bench/sets/web-security, on this machine.

    python3 bench/sets/build_web_security.py

``cases.json`` holds the answer key and names a commit for every change. This puts those
commits in small git mirrors under bench/workspace, and writes the files a run reads next to
``cases.json``, where git ignores them. It fails unless the answer key and the split match
the ones the repository records. Building again is safe.
"""

from __future__ import annotations

import subprocess
import sys
from collections import defaultdict
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bench.runner.epochs import SETS_ROOT, read_json
from bench.sets.builder import (
    MIRRORS,
    Item,
    fetch_commits,
    git,
    pin,
    rank,
    record,
    split,
    write_golden,
    write_json,
)

SEED = "web-security-v1"
OUT = SETS_ROOT / "web-security"
# The Vibe Security Radar revision the cases were taken from.
REVISION = "a3e6d70db653902ae9fe8375c36a600775aa6d67"
# Above every real pull request number, and in an order that does not follow the label.
FIRST_NUMBER = 900001


class Bug(TypedDict):
    advisory: str
    severity: str
    comment: str


class Case(TypedDict):
    """One change: a commit that introduced ``bugs``, or a fix with no known bug."""

    repo: str
    commit: str
    language: str
    bugs: list[Bug]


def numbered(cases: Sequence[Case]) -> dict[str, Case]:
    """Each case under the pull request address it is reviewed as."""
    ordered = sorted(cases, key=lambda c: rank(SEED, f"{c['repo']}:{c['commit']}"))
    return {
        f"https://github.com/{case['repo']}/pull/{number}": case
        for number, case in enumerate(ordered, FIRST_NUMBER)
    }


def pins(clone_url: str, urls: Mapping[str, str], mirrors: Path) -> dict[str, dict]:
    """Fetch one repository's commits, given by address; return each one's pin."""
    mirror = fetch_commits(clone_url, urls.values(), mirrors)
    found = {}
    for url, commit in urls.items():
        title, _, body = git(mirror, "log", "-1", "--format=%B", commit).partition("\n")
        base = git(mirror, "rev-parse", f"{commit}^1").strip()
        found[url] = pin(url, commit, base, title.strip(), body.strip())
    return found


def main() -> None:
    cases = numbered(read_json(OUT / "cases.json"))
    items = (
        Item(url, c["repo"], c["language"], len(c["bugs"])) for url, c in cases.items()
    )
    record(OUT, "subsets.json", split(items, SEED, by_known_bugs=True))
    by_repo: dict[str, dict[str, str]] = defaultdict(dict)
    for url, case in cases.items():
        by_repo[case["repo"]][url] = case["commit"]
    with ThreadPoolExecutor(8) as pool:
        work = [
            pool.submit(pins, f"https://github.com/{repo}.git", urls, MIRRORS)
            for repo, urls in by_repo.items()
        ]
        found = {
            url: found_pin for done in work for url, found_pin in done.result().items()
        }
    shas = {url: found[url] for url in cases}
    golden = defaultdict(list)
    for url, case in cases.items():
        comments = [
            {
                "comment": bug["comment"],
                "severity": bug["severity"],
                "category": "security",
            }
            for bug in case["bugs"]
        ]
        title = shas[url]["description"]["title"]
        golden[case["language"]].append(
            {"pr_title": title, "url": url, "comments": comments}
        )
    golden_sha256 = write_golden(OUT, golden)
    record(
        OUT,
        "epoch.json",
        {"epoch_id": SEED, "upstream_sha": REVISION, "golden_sha256": golden_sha256},
    )
    write_json(OUT / "shas.json", shas)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"{error}\n{error.stderr.decode(errors='replace')}")
