#!/usr/bin/env python3
"""State the smallest difference in bugs found, and in false alarms where a set records
them, that a run over a set's split can detect.

    python3 bench/sets/detectable.py

The spread comes from published reviews of the same pull requests by other reviewers. Each
pair of them is treated as two designs compared on the same pull requests, one review each.
The bugs in one pull request are found or missed together, so the pull request is the unit
that varies and not the bug. A difference counts as detectable when a two-sided test at 95%
confidence would find it 80% of the time.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Iterator, Mapping, Sequence
from itertools import combinations
from pathlib import Path
from statistics import NormalDist, median
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bench.runner.epochs import SETS_ROOT, read_json

CONFIDENCE, POWER = 0.95, 0.80
_Z = NormalDist().inv_cdf
FACTOR = _Z(1 - (1 - CONFIDENCE) / 2) + _Z(POWER)


class _Bugs(TypedDict):
    # Core-profile bugs in the pull request, and how many each reviewer found.
    bugs: int
    found: list[int]


class Spread(_Bugs, total=False):
    # How many comments each left, where the pull request has no known bug.
    comments: list[int]


def standard_error(differences: Sequence[int], bugs: Sequence[int]) -> float:
    """The standard error of a paired difference in recall, clustered by pull request."""
    n, total = len(bugs), sum(bugs)
    ratio = sum(differences) / total
    residuals = (d - ratio * b for d, b in zip(differences, bugs, strict=True))
    return math.sqrt(n / (n - 1) * sum(r * r for r in residuals)) / total


def detectable(spread: Mapping[str, Spread], urls: Sequence[str]) -> list[float]:
    """The smallest detectable difference for each pair of reviewers, in points."""
    rows = [spread[url] for url in urls]
    bugs = [row["bugs"] for row in rows]
    reviewers = range(len(rows[0]["found"]))
    return sorted(
        100
        * FACTOR
        * standard_error([row["found"][a] - row["found"][b] for row in rows], bugs)
        for a, b in combinations(reviewers, 2)
    )


def _comments_detectable(
    spread: Mapping[str, Spread], urls: Sequence[str]
) -> list[float]:
    """The same for the mean number of comments on pull requests without a known bug."""
    ones: dict[str, Spread] = {
        u: {"bugs": 1, "found": spread[u]["comments"]} for u in urls
    }
    return [points / 100 for points in detectable(ones, urls)]


def table(
    subsets: Mapping[str, Sequence[str]], spread: Mapping[str, Spread]
) -> Iterator[str]:
    """The smallest differences for each side, with false alarms when they were counted."""
    clean = any("comments" in row for row in spread.values())
    held_out = subsets["held-out"]
    sizes = [n for n in (40, 80, 160) if n < len(held_out)]
    header = ["Pull requests", "Known bugs", "Typical pair", "Hardest pair"]
    if clean:
        header += ["Changes without a known bug", "Typical pair, comments on each"]
    yield "| " + " | ".join(header) + " |"
    yield "| " + " | ".join("---" for _ in header) + " |"
    for name, urls in (
        *((f"held-out, first {n}", held_out[:n]) for n in sizes),
        (f"held-out, all {len(held_out)}", held_out),
        (f"tuning, all {len(subsets['tuning'])}", subsets["tuning"]),
    ):
        points = detectable(spread, urls)
        bugs = sum(spread[url]["bugs"] for url in urls)
        cells = [name, bugs, f"{median(points):.0f} points", f"{points[-1]:.0f} points"]
        if clean:
            own = [url for url in urls if "comments" in spread[url]]
            cells += [len(own), f"{median(_comments_detectable(spread, own)):.1f}"]
        yield "| " + " | ".join(map(str, cells)) + " |"


if __name__ == "__main__":
    # A set that is not built on this machine has no spread to read.
    for _path in sorted(SETS_ROOT.glob("*/reviewer_spread.json")):
        _subsets = read_json(_path.with_name("subsets.json"))
        print(_path.parent.name, *table(_subsets, read_json(_path)), sep="\n")
