#!/usr/bin/env python3
"""Print the final test's tables from its committed results. Reads one file, calls no model.

    python3 bench/final_test.py

Each pull request lists its known bugs and, for each reviewer, which of them the two judges
said it found, its comment count, false claims, list price and time.
"""

from __future__ import annotations

import json
import random
import statistics
from collections.abc import Callable, Sequence
from itertools import combinations
from pathlib import Path
from typing import TypedDict

RESULTS = Path(__file__).resolve().parent / "final-test" / "results.json"
DRAWS, SEED = 5000, 625


class Bug(TypedDict):
    id: str
    severity: str
    independent: bool


class Review(TypedDict):
    found_sol: list[int]
    found_opus: list[int]
    comments: int
    false_claims: int
    price_usd: float
    seconds: float


class PullRequest(TypedDict):
    url: str
    bugs: list[Bug]
    reviews: dict[str, Review]


class Results(TypedDict):
    reviewers: dict[str, str]
    pull_requests: list[PullRequest]


def load(path: Path = RESULTS) -> Results:
    results: Results = json.loads(path.read_text(encoding="utf-8"))
    return results


def _table(header: tuple[str, ...], rows: Sequence[tuple[str, ...]]) -> str:
    lines = [header, ("---",) * len(header), *rows]
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


def _interval(
    prs: list[PullRequest], score: Callable[[PullRequest], int]
) -> tuple[float, float]:
    """The 95% range of a share of known bugs, resampling whole pull requests."""
    rnd = random.Random(SEED)
    pairs = [(score(pr), len(pr["bugs"])) for pr in sorted(prs, key=lambda p: p["url"])]
    shares = []
    for _ in range(DRAWS):
        drawn = rnd.choices(pairs, k=len(pairs))
        shares.append(100 * sum(s for s, _ in drawn) / sum(n for _, n in drawn))
    shares.sort()
    return shares[DRAWS // 40], shares[-1 - DRAWS // 40]


def found(prs: list[PullRequest], name: str, keep: Callable[[Bug], bool]) -> int:
    return sum(
        keep(pr["bugs"][i]) for pr in prs for i in pr["reviews"][name]["found_sol"]
    )


def tables(results: Results) -> dict[str, str]:
    names, prs = results["reviewers"], results["pull_requests"]
    bugs = [bug for pr in prs for bug in pr["bugs"]]
    main = []
    for name, label in names.items():
        reviews = [pr["reviews"][name] for pr in prs]
        sol = sum(len(r["found_sol"]) for r in reviews)
        opus = sum(len(r["found_opus"]) for r in reviews)

        def hits(pr: PullRequest, name: str = name) -> int:
            return len(pr["reviews"][name]["found_sol"])

        low, high = _interval(prs, hits)
        comments = sum(r["comments"] for r in reviews)
        main.append(
            (
                label,
                f"{100 * sol / len(bugs):.1f}% ({sol})",
                f"{low:.1f} to {high:.1f}",
                str(opus),
                f"${statistics.fmean(r['price_usd'] for r in reviews):.2f}",
                f"{statistics.median(r['seconds'] for r in reviews) / 60:.1f}",
                f"{comments / len(prs):.1f}",
                f"{sum(r['false_claims'] for r in reviews)} of {comments}",
            )
        )
    gaps = []
    for a, b in combinations(names, 2):

        def gap(pr: PullRequest, a: str = a, b: str = b) -> int:
            return len(pr["reviews"][a]["found_sol"]) - len(
                pr["reviews"][b]["found_sol"]
            )

        low, high = _interval(prs, gap)
        mean = 100 * sum(map(gap, prs)) / len(bugs)
        gaps.append(
            (
                f"{names[a]} minus {names[b]}",
                f"{mean:+.1f}",
                f"{low:+.1f} to {high:+.1f}",
            )
        )
    groups: dict[str, Callable[[Bug], bool]] = {
        "High severity": lambda bug: bug["severity"] == "high",
        "Medium severity": lambda bug: bug["severity"] == "medium",
        "Low severity": lambda bug: bug["severity"] == "low",
        "Also found without a reviewer": lambda bug: bug["independent"],
    }
    return {
        "Results": _table(
            (
                "Reviewer",
                "Known bugs found",
                "95% range",
                "Found, second judge",
                "List price per review",
                "Median minutes",
                "Comments per PR",
                "False claims",
            ),
            main,
        ),
        "Differences in known bugs found, in points": _table(
            ("Comparison", "Difference", "95% range"), gaps
        ),
        "Known bugs found by group": _table(
            ("Group", "Known bugs", *names.values()),
            [
                (
                    title,
                    str(sum(map(keep, bugs))),
                    *(str(found(prs, name, keep)) for name in names),
                )
                for title, keep in groups.items()
            ],
        ),
    }


def main() -> int:
    for title, table in tables(load()).items():
        print(f"{title}\n\n{table}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
