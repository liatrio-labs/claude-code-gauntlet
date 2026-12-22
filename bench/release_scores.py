#!/usr/bin/env python3
"""Pool a release's scored lanes into the figures its RELEASES entry publishes.

Each lane lists the runs that reviewed the PRs once; a later run replaces an earlier
one for the PRs both reviewed. Reads stored score packets only::

    python3 bench/release_scores.py                  # every judge of the active epoch
    python3 bench/release_scores.py --disagreements  # bugs the two judges split on
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from bench.report import RELEASES  # noqa: E402
from bench.runner.compare import packet_precision  # noqa: E402
from bench.runner.epochs import DEFAULT_ROOT, load_epoch, read_json  # noqa: E402
from bench.runner.observations import load_packet  # noqa: E402
from bench.runner.populations import resolve_population  # noqa: E402
from bench.runner.profiles import (  # noqa: E402
    COMMENT_LIMITS,
    bugs_found,
    first_comments,
)

RUNS_ROOT = REPO_ROOT / "bench/workspace/runs"
RECALL_POPULATIONS = {
    "full": "gate",
    "fair": "gate-uncontaminated",
    "unseen": "gate-uncontaminated-non-mini",
}


def judge_packet(run_dir, epoch_id, judge):
    """The run's first complete score by ``judge``; a repeat never replaces it."""
    packets = [
        packet
        for path in (Path(run_dir) / "scores" / epoch_id).glob("[!.]*")
        if (packet := load_packet(path)).manifest.evaluator.judge_pin == judge
    ]
    if not packets:
        raise ValueError(f"{Path(run_dir).name} has no {judge} score in {epoch_id}")
    return min(packets, key=lambda p: (p.metadata["ts"], p.root.name))


def lane_packets(lanes, epoch_id, judge, runs_root=RUNS_ROOT):
    """For each lane, the packet that counts for each PR."""
    return [
        {
            url: packet
            for run_id in lane
            for packet in [judge_packet(Path(runs_root) / run_id, epoch_id, judge)]
            for url in packet.manifest.requested_pr_urls
        }
        for lane in lanes
    ]


def require_same_reviews(first, second):
    """Refuse judges that scored different attempts, whose gap is not the judges' own."""
    for index, lanes in enumerate(zip(first, second, strict=True), 1):
        left, right = (
            {url: p.manifest.selected_attempts[url] for url, p in lane.items()}
            for lane in lanes
        )
        if changed := sorted(url for url in left if left[url] != right[url]):
            raise ValueError(
                f"lane {index}: the judges scored different reviews of "
                f"{', '.join(changed)}; score the runs again with both"
            )


def pooled_metrics(lanes, epoch, contamination):
    """Return ``{metric key: (value per lane, pooled value, pooled count)}``."""
    result = {}

    def add(key, pairs, render, *, counted=False):
        total = [sum(column) for column in zip(*pairs, strict=True)]
        result[key] = (
            tuple(render(*pair) for pair in pairs),
            render(*total),
            "{}/{}".format(*total) if counted else None,
        )

    def percent(numerator, denominator):
        return f"{100 * numerator / denominator:.1f}%"

    for key, name in RECALL_POPULATIONS.items():
        population = resolve_population(name, epoch, "core", contamination)
        bug_ids = set(population.bug_ids)
        pairs = []
        for lane in lanes:
            if missing := set(population.pr_urls) - set(lane):
                raise ValueError(f"lane lacks {len(missing)} PR(s) of {name}")
            outcomes = [
                bug.outcome
                for url in population.pr_urls
                for bug in lane[url].observations
                if bug.pr_url == url and bug.bug_id in bug_ids
            ]
            pairs.append((outcomes.count("matched"), len(outcomes)))
        add(key, pairs, percent, counted=True)
    gate = resolve_population("gate", epoch, "core", contamination)
    for limit in COMMENT_LIMITS:
        pairs = []
        for lane in lanes:
            counts = [
                bugs_found(
                    [o for o in lane[url].observations if o.pr_url == url],
                    "core",
                    first_comments(lane[url].candidates, limit),
                )
                for url in gate.pr_urls
            ]
            pairs.append(tuple(map(sum, zip(*counts, strict=True))))
        add(f"first {limit} comments", pairs, percent, counted=True)
    matched, comments = [], []
    for lane in lanes:
        counts = [
            next(c for c in packet_precision(lane[url], gate) if c.pr_url == url)
            for url in gate.pr_urls
        ]
        tp = sum(c.tp for c in counts)
        matched.append((tp, tp + sum(c.fp for c in counts)))
        delivered = sum(
            c.pr_url == url for url in gate.pr_urls for c in lane[url].candidates
        )
        comments.append((delivered, len(gate.pr_urls)))
    add("precision", matched, percent)
    add("comments", comments, lambda total, prs: f"{total / prs:.1f}")
    return result


def disagreements(first, second, epoch):
    """Yield ``(lane, PR, bug, first match, second match)`` where only one judge matched."""
    bugs = {bug.bug_id: bug for bug in epoch.bugs}

    def outcomes(lane):
        return {
            (url, bug.bug_id): next(
                (
                    (match, comment.text)
                    for match in bug.matches
                    if match.kind == "direct"
                    for comment in packet.candidates
                    if comment.candidate_id == match.candidate_id
                ),
                None,
            )
            for url, packet in lane.items()
            for bug in packet.observations
            if bug.pr_url == url
        }

    for index, lanes in enumerate(zip(first, second, strict=True), 1):
        left, right = map(outcomes, lanes)
        for key in sorted(left):
            if (left[key] is None) != (right[key] is None):
                yield index, key[0], bugs[key[1]], left[key], right[key]


def main(argv=None, *, runs_root=RUNS_ROOT, release=None):
    parser = argparse.ArgumentParser(
        description="Pool a release's scored lanes into its published figures."
    )
    parser.add_argument(
        "--disagreements",
        action="store_true",
        help="list the known bugs only one of the epoch's judges matched",
    )
    args = parser.parse_args(argv)
    release = release or RELEASES[0]
    epoch = load_epoch()
    try:
        scored = {
            judge: lane_packets(
                release["pooled"].lanes, epoch.epoch_id, judge, runs_root
            )
            for judge in epoch.evaluator_pins
        }
        require_same_reviews(*scored.values())
        if args.disagreements:
            headline, check = scored.items()
            for lane, url, bug, *sides in disagreements(headline[1], check[1], epoch):
                print(f"## Lane {lane}, {url}\n\nKnown bug: {bug.comment}\n")
                for (judge, _), side in zip((headline, check), sides, strict=True):
                    if side is None:
                        print(f"- {judge}: no match")
                    else:
                        match, comment = side
                        print(f"- {judge}: matched, {match.reasoning}\n\n{comment}")
                print()
            return 0
        contamination = read_json(DEFAULT_ROOT / "contamination.json")
        for judge, lanes in scored.items():
            print(judge)
            for key, value in pooled_metrics(lanes, epoch, contamination).items():
                print(f"  {key}: {value}")
    except ValueError as error:
        print(f"release_scores: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
