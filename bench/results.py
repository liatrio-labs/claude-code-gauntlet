#!/usr/bin/env python3
"""Compare scored runs side by side, one table for each bug set and group of pull requests.

    bench/results.py RUN_ID...

Runs only share a table when they reviewed the same pull requests of the same set and the
same judge and scoring code scored them. Reads stored scores and grades and calls no model.
"""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from bench.grader import store  # noqa: E402
from bench.release_scores import RUNS_ROOT  # noqa: E402
from bench.runner.epochs import (  # noqa: E402
    GoldenEpoch,
    included_bugs,
    load_epoch,
    read_json,
    recorded_epoch_id,
)
from bench.runner.ledger import cost_is_billable  # noqa: E402
from bench.runner.observations import (  # noqa: E402
    ScorePacket,
    failed_reviews,
    judge_score_dir,
    load_packet,
)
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
    "Comments per PR without a known bug",
    "Failed reviews",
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


def _cost(packet: ScorePacket, prs: int) -> str:
    cost = packet.metadata.get("cost_usd")
    if cost is None:
        return "unknown"
    billed = cost_is_billable(packet.metadata)
    return f"${cost / prs:.2f}" + ("" if billed else " (estimate, not billed)")


def row(packet: ScorePacket, epoch: GoldenEpoch, grader: str) -> tuple[str, ...]:
    manifest = read_json(packet.root / "run-provenance.json")
    urls = frozenset(packet.manifest.requested_pr_urls)
    prs = len(urls)
    total = len(packet.candidates)
    profile = epoch.primary_profile
    clean = urls - {bug.pr_url for bug in included_bugs(epoch, profile, urls)}
    on_clean = sum(c.pr_url in clean for c in packet.candidates)
    grades = store.grade_counts(packet, grader)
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
        f"{on_clean / len(clean):.1f}" if clean else "none",
        str(len(failed_reviews(packet))),
        _share(grades["correct_valuable"] + grades["correct_minor"], total)
        if grades
        else "not graded",
        _share(grades["incorrect"], total) if grades else "not graded",
        _cost(packet, prs),
        packet.run_id,
    )


def scored(
    run_id: str, judge: str, runs_root: Path = RUNS_ROOT
) -> tuple[ScorePacket, GoldenEpoch]:
    """The score a run is reported by: its first by ``judge``, on its own bug set."""
    run_dir = runs_root / run_id
    epoch = load_epoch(recorded_epoch_id(read_json(run_dir / "run.json")))
    return load_packet(judge_score_dir(run_dir, judge, epoch.epoch_id)), epoch


def render(
    run_ids: list[str], judge: str, grader: str, runs_root: Path = RUNS_ROOT
) -> str:
    tables = defaultdict(list)
    for run_id in run_ids:
        packet, epoch = scored(run_id, judge, runs_root)
        scope = _scope(epoch, frozenset(packet.manifest.requested_pr_urls))
        # Scoring code that changed between two runs can move a number by itself.
        scorer = packet.manifest.evaluator.evaluator_id[:8]
        tables[scope, tuple(sorted(packet.manifest.requested_pr_urls)), scorer].append(
            row(packet, epoch, grader)
        )
    parts = []
    for (scope, _, scorer), rows in tables.items():
        lines = [HEADER, ("---",) * len(HEADER), *rows]
        parts.append(
            f"## {scope}\n\n"
            f"Judge {judge}, scoring code {scorer}, grader {grader}.\n\n"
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
