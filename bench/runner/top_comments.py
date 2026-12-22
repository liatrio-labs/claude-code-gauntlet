"""Count the known bugs a scored review keeps in its first comments, as posted and as this
checkout would label and order them. Reads stored scores only; no model is called."""

from __future__ import annotations

import argparse
import json
import subprocess
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from bench.runner.epochs import in_profile, load_epoch, read_json
from bench.runner.provenance import ROOT
from bench.runner.score import _severity_of

CUTS = (4, 5, 8)
SEVERITIES = ("critical", "high", "medium", "low", "unknown")

RANK = """
import { readFileSync } from 'node:fs';
import { deliveryGroups } from './workflows/src/dispose.js';
import { groupDelivery } from './workflows/src/groupRanking.js';
import { selectDelivery } from './workflows/src/reviewStages.js';
import { routeVerdict } from './workflows/src/verdict.js';
const reviews = JSON.parse(readFileSync(0, 'utf8'));
console.log(JSON.stringify(reviews.map((findings) => deliveryGroups(selectDelivery(findings.map(routeVerdict)))
  .map(({ primary, corroborators }) => ({ lead: primary.id, severity: groupDelivery(primary, corroborators).severity })))));
"""


@dataclass(frozen=True, slots=True)
class Comment:
    lead: str | None
    severity: str
    bugs: frozenset[str]


@dataclass(frozen=True, slots=True)
class Review:
    pr_url: str
    known_bugs: int
    comments: tuple[Comment, ...]
    findings: tuple[dict[str, Any], ...] | None


def _leads(packet: Path, binding: dict[str, Any]):
    """Map each trace identity to the finding whose comment delivered it."""
    findings = read_json(packet / binding["delivery"]["selected_path"])["findings"]
    # Reviews from before typed verdicts and group stamps cannot be routed again.
    if not all(f.get("verdict") and f.get("delivery_group") for f in findings):
        return None, {}
    lead_of = {
        member: finding["delivery_group"]["lead_id"]
        for finding in findings
        for member in finding["delivery_group"]["finding_ids"]
    }
    trace = read_json(packet / binding["trace_path"])
    leads = {
        version["trace_id"]: lead_of[version["finding"]["id"]]
        for version in trace["versions"]
        if version["finding"]["id"] in lead_of
    }
    return tuple(findings), leads


def _score_by(run: Path, judge: str) -> tuple[Path, dict[str, Any]]:
    """The run's score by ``judge``: the latest one if that is its own, else its only one."""
    scores = {
        p.parent: score
        for p in run.glob("scores/*/*/complete.json")
        if (score := read_json(p.parent / "scores.json"))["manifest"]["evaluator"][
            "judge_pin"
        ]
        == judge
    }
    latest = run / "latest-score.json"
    if latest.exists():
        ref = read_json(latest)
        packet = run / "scores" / ref["epoch_id"] / ref["score_id"]
        if packet in scores:
            return packet, scores[packet]
    if len(scores) != 1:
        raise ValueError(
            f"{run.name}: expected one score by {judge}, found {len(scores)}"
        )
    return scores.popitem()


def load_reviews(run: Path, judge: str) -> dict[str, Review]:
    packet, score = _score_by(run, judge)
    bindings = read_json(packet / "stage_trace_bindings.json")
    profile = score["metadata"]["profile"]
    reviews = {}
    for url in score["manifest"]["requested_pr_urls"]:
        bugs = [
            o
            for o in score["observations"]
            if o["pr_url"] == url and in_profile(o["category"], profile)
        ]
        matched: dict[str, set[str]] = {}
        for bug in bugs:
            for match in bug["matches"]:
                if match["kind"] == "direct":
                    matched.setdefault(match["candidate_id"], set()).add(bug["bug_id"])
        findings, leads = None, {}
        if bindings.get(url, {}).get("delivery"):
            findings, leads = _leads(packet, bindings[url])
        candidates = sorted(
            (c for c in score["candidates"] if c["pr_url"] == url),
            key=lambda c: c["index"],
        )
        comments = tuple(
            Comment(
                next((leads[t] for t in c["source_trace_ids"] if t in leads), None),
                _severity_of(c["text"]).lower(),
                frozenset(matched.get(c["candidate_id"], ())),
            )
            for c in candidates
        )
        reviews[url] = Review(url, len(bugs), comments, findings)
    return reviews


def rerank(reviews: list[Review]) -> list[Review]:
    """Relabel and reorder each review's own comments with this checkout's rules."""
    ranked = json.loads(
        subprocess.run(
            ["node", "--input-type=module", "-e", RANK],
            cwd=ROOT,
            input=json.dumps([r.findings or () for r in reviews]),
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            check=True,
        ).stdout
    )
    result = []
    for review, rows in zip(reviews, ranked, strict=True):
        if review.findings is None:
            result.append(review)
            continue
        place = {row["lead"]: (i, row["severity"]) for i, row in enumerate(rows)}
        comments = sorted(review.comments, key=lambda c: place[c.lead][0])
        result.append(
            replace(
                review,
                comments=tuple(replace(c, severity=place[c.lead][1]) for c in comments),
            )
        )
    return result


def summarize(reviews: list[Review]) -> dict[str, Any]:
    known = sum(r.known_bugs for r in reviews)

    def kept(cut):
        return sum(
            len(frozenset().union(*(c.bugs for c in r.comments[:cut]))) for r in reviews
        )

    comments = [c for r in reviews for c in r.comments]
    labels = Counter(c.severity for c in comments)
    matched = Counter(c.severity for c in comments if c.bugs)
    return {
        "reviews": len(reviews),
        "known_bugs": known,
        "kept": {str(cut or "all"): kept(cut) for cut in (*CUTS, None)},
        "severity": {
            s: {"comments": labels[s], "matched": matched[s]} for s in SEVERITIES
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "lanes",
        nargs="+",
        metavar="RUN[,RUN...]",
        help="scored run directories; within a lane a later run replaces the PRs it reviewed again",
    )
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument(
        "--judge", help="whose scores to read; defaults to the epoch's main judge"
    )
    args = parser.parse_args(argv)
    judge = args.judge or load_epoch().judge_pin
    posted: list[Review] = []
    for lane in args.lanes:
        merged: dict[str, Review] = {}
        for run in lane.split(","):
            merged |= load_reviews(Path(run), judge)
        posted += merged.values()
    unlinked = sum(bool(r.comments) and r.findings is None for r in posted)
    result = {
        "judge": judge,
        "as_posted": summarize(posted),
        "this_checkout": summarize(rerank(posted)),
        "reviews_not_reranked": unlinked,
    }
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    print(f"judge: {judge}")
    for name in ("as_posted", "this_checkout"):
        row = result[name]
        print(f"{name}: {row['reviews']} reviews, {row['known_bugs']} known bugs")
        for cut, count in row["kept"].items():
            print(
                f"  first {cut:>3} comments keep {count} ({count / max(1, row['known_bugs']):.1%})"
            )
        for severity, cell in row["severity"].items():
            print(
                f"  {severity:<8} {cell['comments']} comments, {cell['matched']} matched a known bug"
            )
    if unlinked:
        print(
            f"{unlinked} reviews lack stored delivery evidence and keep their posted order"
        )
    return 0
