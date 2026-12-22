#!/usr/bin/env python3
"""Compare scored runs side by side, one table for each bug set and group of pull requests.

    bench/results.py RUN_ID...

Runs only share a table when they reviewed the same pull requests of the same set and the
same judge scored them. Reads stored scores and grades and calls no model.
"""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from bench.grader import store  # noqa: E402
from bench.release_scores import RUNS_ROOT, judge_packet  # noqa: E402
from bench.runner.epochs import GoldenEpoch, load_epoch, read_json  # noqa: E402
from bench.runner.observations import ScorePacket  # noqa: E402
from bench.runner.profiles import (  # noqa: E402
    COMMENT_LIMITS,
    bugs_found,
    first_comments,
)

HEADER = (
    "Reviewer",
    "Model",
    "Effort",
    "Known bugs found",
    *(f"In its first {n} comments" for n in COMMENT_LIMITS),
    "Comments per PR",
    "Correct comments",
    "Incorrect comments",
    "Cost per PR",
    "Run",
)


def _share(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}% ({part}/{whole})" if whole else "none"


def _scope(epoch: GoldenEpoch, urls: frozenset[str]) -> str:
    """Name the split the pull requests come from, or say that they cross splits."""
    names = [name for name, members in epoch.subsets.items() if urls <= set(members)]
    smallest = min(names, key=lambda name: len(epoch.subsets[name]), default="mixed")
    return f"{epoch.epoch_id}, {smallest}, {len(urls)} pull requests"


def row(packet: ScorePacket, epoch: GoldenEpoch, grader: str) -> tuple[str, ...]:
    manifest = read_json(packet.root / "run-provenance.json")
    prs = len(packet.manifest.requested_pr_urls)
    total = len(packet.candidates)
    profile = epoch.primary_profile
    grades = store.grade_counts(packet, grader)
    cost = packet.metadata.get("cost_usd")
    model = (manifest.get("requested_models") or {}).get("orchestrator")
    return (
        packet.metadata["tool"],
        model or "not recorded",
        manifest.get("child_effort") or "default",
        _share(*bugs_found(packet.observations, profile)),
        *(
            _share(
                *bugs_found(
                    packet.observations,
                    profile,
                    first_comments(packet.candidates, limit),
                )
            )
            for limit in COMMENT_LIMITS
        ),
        f"{total / prs:.1f}",
        _share(grades["correct_valuable"] + grades["correct_minor"], total)
        if grades
        else "not graded",
        _share(grades["incorrect"], total) if grades else "not graded",
        f"${cost / prs:.2f}" if cost is not None else "unknown",
        packet.run_id,
    )


def render(
    run_ids: list[str], judge: str, grader: str, runs_root: Path = RUNS_ROOT
) -> str:
    tables: dict[tuple[str, frozenset[str]], list[tuple[str, ...]]] = defaultdict(list)
    epochs = {}
    for run_id in run_ids:
        run_dir = runs_root / run_id
        epoch = load_epoch(read_json(run_dir / "latest-score.json")["epoch_id"])
        epochs[epoch.epoch_id] = epoch
        packet = judge_packet(run_dir, epoch.epoch_id, judge)
        urls = frozenset(packet.manifest.requested_pr_urls)
        tables[epoch.epoch_id, urls].append(row(packet, epoch, grader))
    parts = []
    for (epoch_id, urls), rows in tables.items():
        lines = [HEADER, ("---",) * len(HEADER), *rows]
        parts.append(
            f"## {_scope(epochs[epoch_id], urls)}\n\nJudge {judge}, grader {grader}.\n\n"
            + "\n".join("| " + " | ".join(line) + " |" for line in lines)
        )
    return "\n\n".join(parts) + "\n"


def main(argv: list[str] | None = None) -> int:
    pins = load_epoch().evaluator_pins
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("runs", nargs="+", metavar="RUN_ID")
    parser.add_argument("--judge", choices=list(pins), default=next(iter(pins)))
    parser.add_argument("--grader", choices=list(pins), default=next(iter(pins)))
    args = parser.parse_args(argv)
    try:
        print(render(args.runs, args.judge, args.grader), end="")
    except (OSError, ValueError) as error:
        print(f"results: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
