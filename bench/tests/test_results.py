"""Comparison tables keep bug sets apart and count bugs in a review's first comments."""

import pytest

from bench import results
from bench.grader import store
from bench.release_scores import judge_packet
from bench.runner.contracts import ScoreRef
from bench.runner.epochs import load_epoch
from bench.runner.observations import BugObservation, Candidate, Match
from bench.runner.profiles import bugs_found, first_comments

FIRST, SECOND = load_epoch(), load_epoch("aacr-v1")
JUDGE = FIRST.judge_pin


def comment(name, index, text, pr="pr"):
    return Candidate(name, pr, "attempt", index, text, None, None)


def test_a_reviews_first_comments_are_its_most_severe_then_its_earliest():
    comments = [
        comment("low", 0, "[LOW] a"),
        comment("plain", 1, "b"),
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
        "anchor": "code-review",
        "requested_models": {"orchestrator": "some-model"},
        "child_effort": "high",
    }
    scored_run("one", FIRST.subsets["smoke"][:1], {JUDGE: (0,)})
    scored_run("two", urls, {JUDGE: (0,)}, SECOND.epoch_id, **baseline)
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
    assert row["Correct comments"] == "not graded"


def test_comments_on_a_pull_request_without_known_bugs_still_cost_precision(two_sets):
    packet = judge_packet(two_sets / "two", SECOND.epoch_id, JUDGE)
    metrics = packet.projection()["metrics"]
    # The pull request with bugs has one unmatched comment, and the other has three.
    assert (metrics["tp"], metrics["fp"], metrics["n_prs"]) == (1, 4, 2)


def test_grades_appear_once_every_comment_has_one(two_sets):
    packet = judge_packet(two_sets / "two", SECOND.epoch_id, JUDGE)
    for index, candidate in enumerate(packet.candidates):
        grade = "incorrect" if index < 2 else "correct_minor"
        store.save(packet, JUDGE, candidate, {"grade": grade})
    (row,) = cells(results.render(["two"], JUDGE, JUDGE, two_sets))
    assert row["Correct comments"] == "66.7% (4/6)"
    assert row["Incorrect comments"] == "33.3% (2/6)"
