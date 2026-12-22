"""Comparison tables keep bug sets apart and count bugs in a review's first comments."""

from dataclasses import replace

import pytest

from bench import results
from bench.grader import store
from bench.runner.contracts import ScoreRef
from bench.runner.epochs import load_epoch
from bench.runner.observations import (
    OPERATIONAL_FAILURE,
    BugObservation,
    Candidate,
    Match,
    TraceCollection,
    judge_score_dir,
    load_packet,
)
from bench.runner.profiles import bugs_found, first_comments

FIRST, SECOND = load_epoch(), load_epoch("aacr-v1")
JUDGE = FIRST.judge_pin


def comment(name, index, text, pr="pr"):
    return Candidate(name, pr, "attempt", index, text, None, None)


def test_a_reviews_first_comments_are_its_most_severe_then_its_earliest():
    comments = [
        comment("low", 0, "[LOW] a"),
        comment("plain", 1, "b reads bounds[high]"),
        comment("high-1", 2, "[HIGH] c"),
        comment("high-2", 3, "[high] d"),
        comment("other", 0, "e", pr="other"),
    ]
    assert first_comments(comments, 2) == {"high-1", "high-2", "other"}
    assert first_comments(comments[:3], 2) == {"high-1", "low"}
    unlabelled = [comment(str(i), i, "x") for i in range(3)]
    assert first_comments(unlabelled, 2) == {"0", "1"}


def test_a_bug_counts_when_any_comment_that_reports_it_is_among_the_first():
    def bug(category, *matches):
        found = tuple(Match(m, 1.0, None, "direct") for m in matches)
        ref = ScoreRef("run", "epoch", "score")
        outcome = "matched" if found else "missed"
        return BugObservation(
            1, ref, "pr", "attempt", "b", category, outcome, found, (), None
        )

    bugs = [bug("bug", "a", "b"), bug("data", "c"), bug("bug"), bug("style", "a")]
    assert bugs_found(bugs, "core") == (2, 3)
    assert bugs_found(bugs, "core", {"b"}) == (1, 3)


@pytest.fixture
def two_sets(scored_run, tmp_path):
    held_out = SECOND.subsets["held-out"]
    known = {bug.pr_url for bug in SECOND.bugs}
    urls = [
        next(url for url in held_out if url in known),
        next(url for url in held_out if url not in known),
    ]
    baseline = {
        "epoch_id": SECOND.epoch_id,
        "anchor": "code-review",
        "child_auth": "subscription",
        "requested_models": {"orchestrator": "some-model"},
        "child_effort": "high",
    }
    scored_run("one", FIRST.subsets["smoke"][:1], {JUDGE: (0,)})
    scored_run("two", urls, {JUDGE: (0,)}, **baseline)
    return tmp_path / "runs"


def cells(table):
    header, _, *rows = [
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in table.splitlines()
        if line.startswith("|")
    ]
    return [dict(zip(header, row, strict=True)) for row in rows]


def test_each_set_gets_its_own_table(two_sets):
    text = results.render(["one", "two"], JUDGE, JUDGE, two_sets)
    first, second = text.split("\n\n## ")
    assert first.startswith(f"## {FIRST.epoch_id}, smoke, 1 pull requests")
    assert second.startswith(f"{SECOND.epoch_id}, held-out, 2 pull requests")
    (row,) = cells(second)
    assert (row["Reviewer"], row["Model"], row["Effort"], row["Run"]) == (
        "claude-code-review",
        "some-model",
        "high",
        "two",
    )
    assert row["Known bugs found"] == row["In its first 4 comments"]
    assert row["Comments per PR"] == "3.0"
    assert row["Comments per PR without a known bug"] == "3.0"
    assert cells(first)[0]["Comments per PR without a known bug"] == "none"
    assert row["Correct comments"] == "not graded"


def test_comments_on_a_pull_request_without_known_bugs_still_cost_precision(two_sets):
    packet = load_packet(judge_score_dir(two_sets / "two", JUDGE, SECOND.epoch_id))
    metrics = packet.projection()["metrics"]
    # The pull request with bugs has two unmatched comments, and the other has three.
    assert (metrics["tp"], metrics["fp"], metrics["n_prs"]) == (1, 5, 2)


def test_grades_appear_once_every_comment_has_one(two_sets):
    packet = load_packet(judge_score_dir(two_sets / "two", JUDGE, SECOND.epoch_id))
    grades = store.of_packet(packet, JUDGE)
    for index, candidate in enumerate(packet.candidates):
        grade = "incorrect" if index < 2 else "correct_minor"
        grades.save(candidate.candidate_id, {"grade": grade})
    (row,) = cells(results.render(["two"], JUDGE, JUDGE, two_sets))
    assert row["Correct comments"] == "66.7% (4/6)"
    assert row["Incorrect comments"] == "33.3% (2/6)"


def test_a_cutoff_a_failure_and_an_estimated_cost_show_in_the_row(
    two_sets, monkeypatch
):
    packet, epoch = results.scored("two", JUDGE, two_sets)
    url = packet.observations[0].pr_url
    matched = next(o for o in packet.observations if o.matches).matches[0].candidate_id
    late = replace(
        packet,
        candidates=tuple(
            replace(c, index=6) if c.candidate_id == matched else c
            for c in packet.candidates
        )
        + tuple(comment(f"new-{i}", i, "x", url) for i in range(3, 6)),
        manifest=replace(
            packet.manifest,
            trace_collection={
                **packet.manifest.trace_collection,
                next(u for u in packet.manifest.requested_pr_urls if u != url): (
                    TraceCollection("unavailable", OPERATIONAL_FAILURE)
                ),
            },
        ),
    )
    monkeypatch.setattr(
        type(packet), "metadata", {**packet.metadata, "cost_usd": 3}, raising=False
    )
    row = dict(zip(results.HEADER, results.row(late, epoch, JUDGE), strict=True))
    found = row["Known bugs found"]
    assert row["In its first 8 comments"] == found
    assert row["In its first 5 comments"].startswith("0.0%") and found[:3] != "0.0"
    assert row["Failed reviews"] == "1"
    assert row["Cost per PR"] == "$1.50 (estimate, not billed)"


def test_scores_from_different_scoring_code_do_not_share_a_table(two_sets, monkeypatch):
    packet, epoch = results.scored("two", JUDGE, two_sets)
    changed = replace(packet.manifest.evaluator, harness_scoring_sha256="f" * 64)
    other = replace(packet, manifest=replace(packet.manifest, evaluator=changed))
    packets = {"two": packet, "three": other}
    monkeypatch.setattr(
        results, "scored", lambda run_id, judge, root: (packets[run_id], epoch)
    )
    text = results.render(["two", "three", "two"], JUDGE, JUDGE, two_sets)
    assert [len(cells(part)) for part in text.split("\n\n## ")] == [2, 1]
