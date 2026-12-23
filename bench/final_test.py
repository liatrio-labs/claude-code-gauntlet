#!/usr/bin/env python3
"""Print the final test's tables from its committed data. Calls no model.

    python3 bench/final_test.py
    python3 bench/final_test.py --pr https://github.com/cline/cline/pull/5955

results.json lists each pull request's known bugs and, for each reviewer, which of them the
two judges said it found, its comment count, false claims, list price and time.
comments.jsonl holds every comment, the bugs each judge matched it to, and whether its claim
held. With --pr, one pull request's bugs and comments are printed to read side by side.
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from collections.abc import Callable, Sequence
from itertools import combinations
from pathlib import Path
from typing import TypedDict

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from bench.runner.epochs import load_epoch  # noqa: E402

DATA = Path(__file__).resolve().parent / "final-test"
FALSE = ("false", "partly_false")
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


class Claims(TypedDict, total=False):
    claim_sol: str
    claim_opus: str


class Comment(Claims):
    pull_request: str
    reviewer: str
    path: str | None
    line: int | None
    text: str
    found_sol: list[int]
    found_opus: list[int]


class Results(TypedDict):
    reviewers: dict[str, str]
    pull_requests: list[PullRequest]


def load() -> Results:
    results: Results = json.loads((DATA / "results.json").read_text(encoding="utf-8"))
    return results


def load_comments() -> list[Comment]:
    lines = (DATA / "comments.jsonl").read_text(encoding="utf-8").split("\n")
    return [json.loads(line) for line in lines if line]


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


def tables(results: Results, comments: list[Comment]) -> dict[str, str]:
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
        posted = sum(r["comments"] for r in reviews)
        main.append(
            (
                label,
                f"{100 * sol / len(bugs):.1f}% ({sol})",
                f"{low:.1f} to {high:.1f}",
                str(opus),
                f"${statistics.fmean(r['price_usd'] for r in reviews):.2f}",
                f"{statistics.median(r['seconds'] for r in reviews) / 60:.1f}",
                f"{posted / len(prs):.1f}",
                f"{sum(r['false_claims'] for r in reviews)} of {posted}",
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
    claims = []
    for name, label in names.items():
        mine = [c for c in comments if c["reviewer"] == name]
        flagged = [c for c in mine if c.get("claim_sol") in FALSE]
        claims.append(
            (
                label,
                str(len(mine)),
                str(sum("claim_sol" in c for c in mine)),
                str(len(flagged)),
                str(sum(c.get("claim_opus") in FALSE for c in flagged)),
            )
        )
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
        "Comments with a false claim": _table(
            (
                "Reviewer",
                "Comments",
                "Matched no known bug",
                "Flagged by the main judge",
                "Also flagged by the second",
            ),
            claims,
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


def show(results: Results, comments: list[Comment], url: str) -> str:
    """One pull request's known bugs, then every comment each reviewer posted on it."""
    pr = next((p for p in results["pull_requests"] if p["url"] == url), None)
    if pr is None:
        raise SystemExit(
            f"final_test: {url} is not one of the final test's pull requests"
        )
    text = {bug.bug_id: bug.comment for bug in load_epoch("aacr-v1").bugs}
    parts = [f"# {url}", "## Known bugs"]
    parts += [
        f"{i}. [{bug['severity']}] {text[bug['id']]}"
        for i, bug in enumerate(pr["bugs"])
    ]
    for name, label in results["reviewers"].items():
        parts.append(f"## {label}")
        for c in comments:
            if (c["pull_request"], c["reviewer"]) != (url, name):
                continue
            verdicts = [
                f"main judge: bugs {c['found_sol'] or 'none'}",
                f"second judge: bugs {c['found_opus'] or 'none'}",
            ]
            if "claim_sol" in c:
                verdicts.append(f"claim, main judge: {c['claim_sol']}")
            if "claim_opus" in c:
                verdicts.append(f"claim, second judge: {c['claim_opus']}")
            parts.append(
                f"### {c['path']}:{c['line']}\n({'; '.join(verdicts)})\n\n{c['text']}"
            )
    return "\n\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print the final test's results.")
    parser.add_argument("--pr", metavar="URL", help="show one pull request's comments")
    args = parser.parse_args(argv)
    results, comments = load(), load_comments()
    if args.pr:
        print(show(results, comments, args.pr))
        return 0
    for title, table in tables(results, comments).items():
        print(f"{title}\n\n{table}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
