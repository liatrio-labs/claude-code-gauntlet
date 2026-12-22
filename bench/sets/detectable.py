#!/usr/bin/env python3
"""State the smallest difference in bugs found that a run over a set's split can detect.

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


class Spread(TypedDict):
    # Core-profile bugs in the pull request, and how many each reviewer found.
    bugs: int
    found: list[int]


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


def table(root: Path) -> Iterator[str]:
    spread = read_json(root / "reviewer_spread.json")
    subsets = read_json(root / "subsets.json")
    yield "| Pull requests | Known bugs | Typical pair | Hardest pair |"
    yield "| --- | --- | --- | --- |"
    held_out = subsets["held-out"]
    for name, urls in (
        *((f"held-out, first {n}", held_out[:n]) for n in (40, 80)),
        (f"held-out, all {len(held_out)}", held_out),
        (f"tuning, all {len(subsets['tuning'])}", subsets["tuning"]),
    ):
        points = detectable(spread, urls)
        bugs = sum(spread[url]["bugs"] for url in urls)
        yield (
            f"| {name} | {bugs} | {median(points):.0f} points | {points[-1]:.0f} points |"
        )


if __name__ == "__main__":
    print("\n".join(table(SETS_ROOT / "aacr")))
