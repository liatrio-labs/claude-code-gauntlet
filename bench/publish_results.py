#!/usr/bin/env python3
"""Write the current release's benchmark results into docs/plugin.md and bench/REFERENCE.md.

The first ``RELEASES`` entry in bench/report.py holds the only copy of the
published numbers. Every span that shows them is generated here, and a bench
test fails when a committed span differs from a fresh render::

    python3 bench/publish_results.py          # rewrite the spans
    python3 bench/publish_results.py --check  # exit 1 when a span is stale

Both exit 2, writing nothing, when the entry or a marker is wrong.

A span is either the lines between ``<!-- bench:NAME:begin -->`` and
``<!-- bench:NAME:end -->``, or one line ending in ``<!-- bench:NAME -->``.
"""

import argparse
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from bench.report import (  # noqa: E402
    DEFAULT_LEDGER,
    RELEASES,
    load_ledger,
    score_identity,
)

FILES = {
    "docs/plugin.md": ("pitch", "cost", "results"),
    "bench/REFERENCE.md": ("release",),
}
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def _whole(value):
    return int(Decimal(str(value)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
    return "\n".join([*lines, *("| " + " | ".join(row) + " |" for row in rows)])


def _checked(release, run_ids):
    """Return the pooled entry once every lane run is in the release's epoch."""
    p = release.get("pooled")
    if p is None:
        raise ValueError(f"{release['label']}: only a pooled release can be published")
    missing = [run for lane in p.lanes for run in lane if run not in run_ids]
    if missing:
        raise ValueError(
            f"{release['label']}: lane runs missing from epoch "
            f"{release['epoch_id']}: {', '.join(missing)}"
        )
    return p


def epoch_run_ids(rows, epoch_id):
    """Run ids scored in ``epoch_id``, the rows the dashboard shows for that release."""
    return {
        row.get("run_id")
        for row in rows
        if (row.get("epoch_id") or score_identity(row).epoch_id) == epoch_id
    }


def render(release, run_ids):
    """Map each span name to its generated text."""
    p = _checked(release, run_ids)
    metrics = {m.key: m for m in p.metrics}
    lanes = len(p.lanes)
    times = "once" if lanes == 1 else f"{WORDS.get(lanes, lanes)} times"
    runs = "one run" if lanes == 1 else f"{WORDS.get(lanes, lanes)} runs"
    reviews = lanes * p.prs
    minutes, cost, auth = p.minutes, p.cost_usd, p.auth_modes

    def pct(key):
        return f"{_whole(metrics[key].pooled.rstrip('%'))}%"

    second = ("Second judge",) if p.cross_check else ()

    def check(metric):
        return (metric.cross_check,) if p.cross_check else ()

    pitch = (
        "- **It catches real bugs.** On a [public benchmark](#benchmark-results) of "
        f"{p.prs} real PRs with {p.bugs} known bugs, it caught {pct('full')} of them "
        f"over {runs}, and {pct('unseen')} on the PRs outside our tuning set."
    )
    session = (
        f"The benchmark below ran from a session on {p.session}.\n"
        f"There, a review took a median of {_whole(minutes['median'])} minutes, "
        f"from {_whole(minutes['low'])} to {_whole(minutes['high'])}.\n"
        "Claude Code's own cost estimate at API prices had a median of "
        f"${cost['median']:.2f} per review, and 80% fell between ${cost['p10']:.2f} "
        f"and ${cost['p90']:.2f}."
    )
    results = "\n\n".join(
        [
            f"We reviewed the same {p.prs} PRs {times} on Claude Code "
            f"{p.claude_code}, from a session on {p.session}.\n"
            f"A pinned judge, `{p.judge}`, scored every comment."
            + (
                f"\nA second judge, `{p.cross_check}`, scored the same comments as a check."
                if p.cross_check
                else ""
            ),
            _table(
                ("Measure", release["label"], *second),
                [(m.title(p), m.pooled, *check(m)) for m in metrics.values()],
            ),
            "\n".join(p.readme_note),
        ]
    )
    history = "\n\n".join(
        [
            f"The {release['label']} result covers the Full test set: {p.prs} PRs "
            f"with {p.bugs} bugs, reviewed {times}.\n"
            f"Session: {p.session}; judge: `{p.judge}`; "
            + (f"second judge: `{p.cross_check}`; " if p.cross_check else "")
            + f"Claude Code {p.claude_code}.\n"
            + p.note,
            "\n".join(
                f"- Lane {i}: " + " + ".join(f"`{run}`" for run in lane)
                for i, lane in enumerate(p.lanes, 1)
            ),
            _table(
                (
                    "Measure",
                    *(f"Lane {i}" for i in range(1, lanes + 1)),
                    "Pooled",
                    *second,
                ),
                [
                    (
                        m.title(p),
                        *m.lanes,
                        f"{m.pooled} ({m.count})" if m.count else m.pooled,
                        *check(m),
                    )
                    for m in metrics.values()
                ],
            ),
            f"Time and cost cover the {reviews} pooled reviews.\n"
            "Wall time, from each attempt's recorded start and end, had a median of "
            f"{minutes['median']} minutes and ranged from {minutes['low']} to {minutes['high']}.\n"
            "Cost is Claude Code's own `total_cost_usd` for each review: "
            f"median ${cost['median']:.2f}, 10th percentile ${cost['p10']:.2f}, "
            f"90th percentile ${cost['p90']:.2f}.\n"
            f"{auth['subscription']} of the {reviews} reviews ran on a subscription, so for "
            "those the cost figure is Claude Code's estimate at API prices, not billed spend.\n"
            f"The other {auth['api']} are `auth_mode=api` spend.",
            "\n".join(p.history_note),
        ]
    )
    return {"pitch": pitch, "cost": session, "results": results, "release": history}


def apply(text, names, spans):
    """Replace each named span in ``text``; a missing or repeated marker is an error."""
    for name in names:
        body = spans[name]
        tag = f"<!-- bench:{name} -->"
        line = re.compile(r"^.*" + re.escape(tag) + r"$", re.M)
        block = re.compile(
            re.escape(f"<!-- bench:{name}:begin -->")
            + r"\n.*?"
            + re.escape(f"<!-- bench:{name}:end -->"),
            re.S,
        )
        pattern, new = (
            (line, f"{body} {tag}")
            if line.search(text)
            else (
                block,
                f"<!-- bench:{name}:begin -->\n{body}\n<!-- bench:{name}:end -->",
            )
        )
        markers = (
            [tag]
            if pattern is line
            else [f"<!-- bench:{name}:begin -->", f"<!-- bench:{name}:end -->"]
        )
        if any(text.count(marker) != 1 for marker in markers):
            raise ValueError(f"expected one bench:{name} span")
        text = pattern.sub(lambda _match, new=new: new, text)
    return text


def main(argv=None, root=REPO_ROOT, releases=RELEASES, ledger=DEFAULT_LEDGER):
    parser = argparse.ArgumentParser(
        description="Publish benchmark results into the docs."
    )
    parser.add_argument(
        "--check", action="store_true", help="exit 1 when a span is stale"
    )
    args = parser.parse_args(argv)
    release = releases[0]
    pending = []
    try:
        spans = render(
            release, epoch_run_ids(load_ledger(ledger), release.get("epoch_id"))
        )
        for name, span_names in FILES.items():
            path = Path(root) / name
            text = path.read_text(encoding="utf-8")
            fresh = apply(text, span_names, spans)
            if fresh != text:
                pending.append((name, path, fresh))
    except ValueError as error:
        print(f"publish_results: {error}", file=sys.stderr)
        return 2
    # Every span renders before any file is written, so the files never disagree.
    if not args.check:
        for _name, path, fresh in pending:
            path.write_text(fresh, encoding="utf-8")
    stale = [name for name, _path, _fresh in pending]
    verb = "stale" if args.check else "updated"
    for name in stale:
        print(f"{verb}: {name}")
    return 1 if args.check and stale else 0


if __name__ == "__main__":
    raise SystemExit(main())
