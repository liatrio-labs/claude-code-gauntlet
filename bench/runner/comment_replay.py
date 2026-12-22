"""Replay delivery rules against scored inline comments without calling a model."""

from __future__ import annotations

import argparse
import html
import json
import subprocess
from collections import Counter, defaultdict
from collections.abc import Collection
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Literal, TypedDict

from bench.runner.epochs import in_profile, read_json
from bench.runner.provenance import ROOT
from bench.runner.score import _resolve_pr_dir, _severity_of

CUTS = (4, 5, 8)
SEVERITIES = ("critical", "high", "medium", "low", "unknown")
Finding = dict[str, Any]
Bucket = Literal["noise", "valid_extra"]

# Group membership is stored evidence. Reroute and rank the surviving members
# using the checkout's policy, without asking the grouping model again.
RANK = """
import { readFileSync } from 'node:fs';
import { chooseGroupLead, earnsInline, groupDelivery, rankFindings } from './workflows/src/groupRanking.js';
import { routeVerdict, verdictRule } from './workflows/src/verdict.js';

const { reviews, reviewers, bar, top, ignoreChallenge } = JSON.parse(readFileSync(0, 'utf8'));
function validatorOnly(f) {
  const { challenge_verdict, challenge_refutation_check, refutation_check, ...rest } = f;
  return { ...rest, verdict: f.validator_verdict, refutation_check: f.validator_refutation_check };
}
function reviewerAllowed(f) {
  return reviewers === null || reviewers.includes(f.agent);
}
function survivesValidator(f) {
  return verdictRule(validatorOnly(f)).status === 'admitted';
}
function rerank(groups, filtered) {
  const rows = [];
  for (const [index, group] of groups.entries()) {
    const members = group.members.filter(f => !filtered || (
      reviewerAllowed(f) && (!ignoreChallenge || survivesValidator(f))
    )).map(f => {
      const current = filtered && ignoreChallenge ? validatorOnly(f) : { ...f };
      return current.verdict ? routeVerdict(current) : current;
    });
    if (!members.length || (filtered && !earnsInline(members, bar))) continue;
    const lead = chooseGroupLead(members);
    rows.push({ ...groupDelivery(lead, members.filter(f => f !== lead)), index,
      approximate: !members.some(f => f.id === group.lead) });
  }
  const ranked = rankFindings(rows);
  return (filtered && top !== null ? ranked.slice(0, top) : ranked)
    .map(({ index, severity, approximate }) => ({ index, severity, approximate }));
}
console.log(JSON.stringify(reviews.map(({ groups, removed }) => ({
  ranked: rerank(groups, false),
  kept: rerank(groups, true),
  restored: ignoreChallenge ? removed.filter(f =>
    reviewerAllowed(f) && survivesValidator(f) && verdictRule(f).status !== 'admitted'
  ).length : 0,
}))));
"""


@dataclass(frozen=True, slots=True)
class Group:
    lead: str
    members: tuple[Finding, ...]


@dataclass(frozen=True, slots=True)
class Comment:
    group: Group | None
    severity: str
    bugs: frozenset[str]
    bucket: Bucket | None
    approximate: bool = False


@dataclass(frozen=True, slots=True)
class Review:
    pr_url: str
    judge: str
    known_bugs: int
    comments: tuple[Comment, ...]
    removed: tuple[Finding, ...] = ()
    restored: int = 0


class RankRow(TypedDict):
    index: int
    severity: str
    approximate: bool


def _score_packet(run: Path, judge: str | None) -> tuple[Path, dict[str, Any]]:
    packets = [
        (p.parent, read_json(p.parent / "scores.json"))
        for p in sorted(run.glob("scores/*/*/complete.json"))
    ]
    pins = {s["manifest"].get("evaluator", {}).get("judge_pin") for _, s in packets}
    if judge is None and len(pins) > 1:
        raise ValueError(
            f"{run.name}: multiple judge pins {sorted(map(str, pins))}; specify --judge"
        )
    if judge is not None:
        packets = [
            (p, s)
            for p, s in packets
            if s["manifest"].get("evaluator", {}).get("judge_pin") == judge
        ]
    latest = run / "latest-score.json"
    if latest.is_file():
        ref = read_json(latest)
        target = run / "scores" / ref["epoch_id"] / ref["score_id"]
        for packet, score in packets:
            if packet == target:
                return packet, score
    if len(packets) != 1:
        raise ValueError(
            f"{run.name}: expected one score for judge {judge!r}, found {len(packets)}"
        )
    return packets[0]


def _artifact(dirs: list[Path], pattern: str) -> Path | None:
    for directory in dirs:
        paths = sorted(directory.glob(pattern))
        if len(paths) > 1:
            raise ValueError(f"{directory}: ambiguous {pattern}")
        if paths:
            return paths[0]
    return None


def _artifact_dirs(
    run: Path, packet: Path, url: str, attempt: str | None
) -> list[Path]:
    pr_dir = _resolve_pr_dir(run, url)
    dirs = []
    if attempt:
        for root in (packet / "sources", run):
            dirs.extend(sorted((root / "attempts").glob(f"*/{attempt}/artifacts")))
    if not dirs:
        dirs.extend((packet / "sources" / pr_dir.name, pr_dir))
    return dirs


def _groups(findings: list[Finding]) -> tuple[Group, ...]:
    members: dict[str, list[Finding]] = defaultdict(list)
    for finding in findings:
        stamp = finding.get("delivery_group") or {}
        key = (
            stamp.get("issue_key") or finding.get("consolidation_key") or finding["id"]
        )
        members[key].append(finding)
    groups = []
    for group in members.values():
        stamp = group[0].get("delivery_group") or {}
        lead = stamp.get("lead_id") or next(
            (f["id"] for f in group if f.get("consolidation_primary")), group[0]["id"]
        )
        groups.append(Group(lead, tuple(group)))
    return tuple(groups)


def _trace_links(
    packet: Path, binding: dict[str, Any], groups: tuple[Group, ...]
) -> dict[str, Group]:
    by_member = {f["id"]: group for group in groups for f in group.members}
    links = {
        f["trace_id"]: group
        for group in groups
        for f in group.members
        if f.get("trace_id")
    }
    if binding.get("trace_path"):
        path = packet / binding["trace_path"]
        if path.is_file():
            for version in read_json(path)["versions"]:
                if group := by_member.get(version["finding"]["id"]):
                    links[version["trace_id"]] = group
    return links


def _normalize(text: str) -> str:
    return "".join(c for c in html.unescape(html.unescape(text)).lower() if c.isalnum())


def _title_matches(candidate: dict[str, Any], group: Group) -> bool:
    head = _normalize(candidate["text"][:400])
    lead = next((f for f in group.members if f["id"] == group.lead), None)
    if lead is None:
        return False
    verdict_comment = (lead.get("verdict") or {}).get("comment") or {}
    titles = [verdict_comment.get("title"), lead.get("title")]
    return any((title := _normalize(t)[:60]) and title in head for t in titles if t)


def _attribute(candidates, groups, links) -> list[Group | None]:
    # Reserve explicit links before trying text, so a fuzzy match cannot steal a
    # group from a later comment with direct provenance.
    assigned: list[Group | None] = [None] * len(candidates)
    used: set[str] = set()
    linked: set[int] = set()
    for i, candidate in enumerate(candidates):
        trace_hits = {
            links[t].lead: links[t]
            for t in candidate.get("source_trace_ids", ())
            if t in links
        }
        if trace_hits:
            linked.add(i)
        if len(trace_hits) == 1:
            group = next(iter(trace_hits.values()))
            if group.lead not in used:
                assigned[i] = group
                used.add(group.lead)
    for i, candidate in enumerate(candidates):
        if i in linked:
            continue
        hits = [
            g for g in groups if g.lead not in used and _title_matches(candidate, g)
        ]
        if len(hits) > 1:
            hits = [
                g
                for g in hits
                if any(f.get("file") == candidate.get("path") for f in g.members)
            ]
        if len(hits) == 1:
            assigned[i] = hits[0]
            used.add(hits[0].lead)
    return assigned


def load_reviews(
    run: Path,
    judge: str | None = None,
    *,
    ignore_challenge: bool = False,
    skip: Collection[str] = (),
) -> dict[str, Review | None]:
    packet, score = _score_packet(run, judge)
    binding_path = packet / "stage_trace_bindings.json"
    bindings = read_json(binding_path) if binding_path.is_file() else {}
    pin = str(score["manifest"].get("evaluator", {}).get("judge_pin"))
    profile = score["metadata"]["profile"]
    attempts = score["manifest"].get("selected_attempts", {})
    buckets = {a["candidate_id"]: a["bucket"] for a in score["adjudications"]}
    reviews: dict[str, Review | None] = {}
    for url in score["manifest"]["requested_pr_urls"]:
        if url in skip:
            continue
        dirs = _artifact_dirs(run, packet, url, attempts.get(url))
        binding = bindings.get(url, {})
        delivery = binding.get("delivery") or {}
        post = (
            packet / delivery["selected_path"]
            if delivery.get("selected_path")
            else None
        )
        if post is None or not post.is_file():
            post = _artifact(dirs, "code-gauntlet-post-review-*.json")
        if post is None:
            reviews[url] = None
            continue
        findings = read_json(post)["findings"]
        groups = _groups(findings)
        links = _trace_links(packet, binding, groups)
        candidates = sorted(
            (
                c
                for c in score["candidates"]
                if c["pr_url"] == url and c.get("surface", "inline") == "inline"
            ),
            key=lambda c: c["index"],
        )
        matched: dict[str, set[str]] = defaultdict(set)
        bugs = set()
        for bug in score["observations"]:
            if bug["pr_url"] == url and in_profile(bug["category"], profile):
                bugs.add(bug["bug_id"])
                for match in bug["matches"]:
                    matched[match["candidate_id"]].add(bug["bug_id"])
        comments = tuple(
            Comment(
                group,
                _severity_of(c["text"]).lower(),
                frozenset(matched[c["candidate_id"]]),
                buckets.get(c["candidate_id"]),
            )
            for c, group in zip(
                candidates, _attribute(candidates, groups, links), strict=True
            )
        )
        removed: tuple[Finding, ...] = ()
        if ignore_challenge:
            raw_path = _artifact(dirs, "code-gauntlet-findings-*.json")
            if raw_path is None:
                raise ValueError(
                    f"{run.name}: {url}: missing findings for --ignore-challenge"
                )
            raw = read_json(raw_path)
            all_findings = raw if isinstance(raw, list) else raw["findings"]
            posted_ids = {f["id"] for f in findings}
            removed = tuple(
                f
                for f in all_findings
                if f.get("challenge_verdict") and f["id"] not in posted_ids
            )
        reviews[url] = Review(url, pin, len(bugs), comments, removed)
    return reviews


def load_lane(lane: str, judge: str | None, *, ignore_challenge: bool) -> list[Review]:
    merged: dict[str, Review] = {}
    for name in reversed(lane.split(",")):
        run = Path(name)
        for url, review in load_reviews(
            run, judge, ignore_challenge=ignore_challenge, skip=merged
        ).items():
            if review is None:
                raise ValueError(f"{run.name}: {url}: missing delivery artifacts")
            merged[url] = review
    return list(merged.values())


def _ranked(review: Review, rows: list[RankRow], restored: int = 0) -> Review:
    traced = [c for c in review.comments if c.group is not None]
    ranked = iter(
        replace(
            traced[row["index"]],
            severity=row["severity"],
            approximate=row["approximate"],
        )
        for row in rows
    )
    # Unknown groups have no ranking evidence. Preserve their posted positions
    # while filling the other slots with surviving ranked comments.
    comments = (c if c.group is None else next(ranked, None) for c in review.comments)
    return replace(
        review, comments=tuple(c for c in comments if c is not None), restored=restored
    )


def replay(
    reviews: list[Review], *, reviewers, bar, top, ignore_challenge
) -> tuple[list[Review], list[Review]]:
    payload = {
        "reviews": [
            {
                "groups": [
                    {"lead": c.group.lead, "members": c.group.members}
                    for c in review.comments
                    if c.group is not None
                ],
                "removed": review.removed,
            }
            for review in reviews
        ],
        "reviewers": reviewers,
        "bar": bar,
        "top": top,
        "ignoreChallenge": ignore_challenge,
    }
    results = json.loads(
        subprocess.run(
            ["node", "--input-type=module", "-e", RANK],
            cwd=ROOT,
            input=json.dumps(payload),
            stdout=subprocess.PIPE,
            encoding="utf-8",
            check=True,
        ).stdout
    )
    ranked, kept = [], []
    for review, result in zip(reviews, results, strict=True):
        ranked.append(_ranked(review, result["ranked"]))
        kept.append(_ranked(review, result["kept"], result["restored"]))
    return ranked, kept


def summarize(reviews: list[Review]) -> dict[str, Any]:
    def caught(cut):
        return sum(
            len(frozenset().union(*(c.bugs for c in r.comments[:cut]))) for r in reviews
        )

    comments = [c for r in reviews for c in r.comments]
    labels = Counter(c.severity for c in comments)
    matched = Counter(c.severity for c in comments if c.bugs)
    return {
        "judge": reviews[0].judge if reviews else None,
        "reviews": len(reviews),
        "known_bugs": sum(r.known_bugs for r in reviews),
        "caught": caught(None),
        "comments": len(comments),
        "comments_per_pr": len(comments) / max(1, len(reviews)),
        "noise": sum(not c.bugs and c.bucket == "noise" for c in comments),
        "valid_extra": sum(not c.bugs and c.bucket == "valid_extra" for c in comments),
        "untraced": sum(c.group is None for c in comments),
        "approximate": sum(c.approximate for c in comments),
        "unjudged_restored": sum(r.restored for r in reviews),
        "kept": {str(cut or "all"): caught(cut) for cut in (*CUTS, None)},
        "severity": {
            s: {"comments": labels[s], "matched": matched[s]} for s in SEVERITIES
        },
    }


def _report(posted, ranked, kept):
    return {
        "as_posted": summarize(posted),
        "this_checkout": summarize(ranked),
        "replay": summarize(kept),
    }


def _print_report(name, report):
    print(f"{name} (judge {report['as_posted']['judge']})")
    for view, row in report.items():
        print(
            f"  {view}: {row['caught']}/{row['known_bugs']} known bugs, "
            f"{row['reviews']} reviews, {row['comments']} comments "
            f"({row['comments_per_pr']:.1f}/PR), {row['noise']} noise, "
            f"{row['valid_extra']} valid extra, {row['untraced']} untraced, "
            f"{row['approximate']} approximate, {row['unjudged_restored']} unjudged restored"
        )
        for cut, count in row["kept"].items():
            print(
                f"    first {cut:>3} comments keep {count} ({count / max(1, row['known_bugs']):.1%})"
            )
        for severity, cell in row["severity"].items():
            print(
                f"    {severity:<8} {cell['comments']} comments, {cell['matched']} matched a known bug"
            )


def _parse_bar(value):
    try:
        bar = json.loads(value)
    except json.JSONDecodeError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc
    if not isinstance(bar, list) or any(
        not isinstance(row, dict)
        or set(row) - {"agents", "consequences"}
        or ("agents" in row and (type(row["agents"]) is not int or row["agents"] < 1))
        or (
            "consequences" in row
            and (
                not isinstance(row["consequences"], list)
                or any(not isinstance(c, str) for c in row["consequences"])
            )
        )
        for row in bar
    ):
        raise argparse.ArgumentTypeError("expected an array of delivery bar rows")
    return bar


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "lanes",
        nargs="+",
        metavar="RUN[,RUN...]",
        help="later runs in a lane replace PRs reviewed again",
    )
    parser.add_argument(
        "--judge", help="judge pin (required when a run has multiple judges)"
    )
    parser.add_argument(
        "--bar", type=_parse_bar, help="JSON array of delivery bar rows"
    )
    parser.add_argument(
        "--reviewers",
        type=lambda s: [name.strip() for name in s.split(",")],
        help="comma-separated agents to retain",
    )
    parser.add_argument(
        "--top", type=int, help="maximum ranked, traced comments per PR"
    )
    parser.add_argument(
        "--ignore-challenge", action="store_true", help="use validator verdicts"
    )
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)
    if args.top is not None and args.top < 0:
        parser.error("--top must be nonnegative")
    lanes = [
        load_lane(lane, args.judge, ignore_challenge=args.ignore_challenge)
        for lane in args.lanes
    ]
    posted = [review for lane in lanes for review in lane]
    # Two judges count the same comments differently, so their totals never add up.
    pins = sorted({review.judge for review in posted})
    if len(pins) > 1:
        parser.error(f"these runs were scored by different judges {pins}; pass --judge")
    # A misspelled reviewer would otherwise read as one that changes nothing.
    agents = {
        str(f.get("agent"))
        for review in posted
        for f in (
            *review.removed,
            *(m for c in review.comments if c.group for m in c.group.members),
        )
    }
    if unknown := set(args.reviewers or ()) - agents:
        parser.error(
            f"no finding in these runs came from {sorted(unknown)}; "
            f"reviewers with findings: {sorted(agents)}"
        )
    ranked, kept = replay(
        posted,
        reviewers=args.reviewers,
        bar=args.bar,
        top=args.top,
        ignore_challenge=args.ignore_challenge,
    )
    pooled = _report(posted, ranked, kept)
    reports = []
    start = 0
    for name, lane in zip(args.lanes, lanes, strict=True):
        end = start + len(lane)
        reports.append(
            {"lane": name, **_report(lane, ranked[start:end], kept[start:end])}
        )
        start = end
    if args.json:
        print(json.dumps({"lanes": reports, "pooled": pooled}, indent=2))
    else:
        for report in reports:
            _print_report(
                report["lane"], {k: v for k, v in report.items() if k != "lane"}
            )
        _print_report("pooled", pooled)
    return 0
