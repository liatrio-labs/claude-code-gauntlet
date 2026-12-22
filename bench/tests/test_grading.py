"""The comment grader: what it may read, what it may spend, and how its grades are kept."""

import json
import re

import pytest

from bench import grade
from bench.grader import store
from bench.grader.grade import MAX_REPLIES, Change, Comment, grade_comment
from bench.runner.contracts import ScoreRef
from bench.runner.judges import Route
from bench.runner.observations import load_packet

PIN = "gpt-6.2-sol"
ROUTE = Route("https://judge.invalid/v1/", "test")
COMMENT = Comment("Averages an empty list", "a.py", "line 2", "Add an average")
HOLDS = {"claim": "holds", "worth": "valuable", "reason": "a.py divides by len(xs)"}


@pytest.fixture
def change(git_repo):
    root, git = git_repo
    (root / "a.py").write_text("def mean(xs):\n    return 0\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-qm", "base")
    base = git("rev-parse", "HEAD")
    (root / "a.py").write_text(
        "def mean(xs):\n    return sum(xs) / len(xs)\n", encoding="utf-8"
    )
    git("commit", "-qam", "change")
    return Change(root, base, git("diff", base, "HEAD"))


class Model:
    """Plays back replies and keeps the messages it was sent."""

    def __init__(self, *replies, usage=True):
        self.replies, self.usage, self.sent = list(replies), usage, []

    def __call__(self, url, headers, payload):
        self.sent.append(payload["messages"][-1]["content"])
        reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        content = reply if isinstance(reply, str) else json.dumps(reply)
        usage = {"prompt_tokens": 100_000, "completion_tokens": 0}
        return {
            "model": PIN,
            "choices": [{"message": {"content": content}}],
            **({"usage": usage} if self.usage else {}),
        }


def read(*requests):
    return {"requests": list(requests)}


def test_the_grader_reads_code_before_and_after_the_change(change):
    model = Model(
        read(
            {"tool": "read_file", "path": "a.py", "start": 2},
            {"tool": "read_file", "path": "a.py", "version": "before"},
            {"tool": "search", "pattern": r"len\(xs\)"},
            {"tool": "diff", "path": "a.py"},
        ),
        HOLDS,
    )
    verdict = grade_comment(COMMENT, change, PIN, ROUTE, model)
    assert (verdict["grade"], verdict["replies"]) == ("correct_valuable", 2)
    after, before, found, diff = re.findall(r"<result.*?</result>", model.sent[1], re.S)
    assert "2:     return sum(xs) / len(xs)" in after and "1: def" not in after
    assert "2:     return 0" in before
    assert "a.py:2:" in found
    assert "+    return sum(xs) / len(xs)" in diff


@pytest.mark.parametrize(
    "request_",
    [
        {"tool": "read_file", "path": "../outside"},
        {"tool": "read_file", "path": "/etc/hosts"},
        {"tool": "read_file", "path": "link"},
        {"tool": "shell", "command": "id"},
        {"tool": "search", "pattern": "("},
        "a.py",
    ],
)
def test_a_request_outside_the_checkout_is_an_error_the_grader_sees(
    change, tmp_path, request_
):
    (tmp_path / "outside").write_text("secret", encoding="utf-8")
    (change.tree / "link").symlink_to(tmp_path / "outside")
    model = Model(read(request_), HOLDS)
    assert grade_comment(COMMENT, change, PIN, ROUTE, model)["replies"] == 2
    assert "error: " in model.sent[1] and "secret" not in model.sent[1]


@pytest.mark.parametrize(
    ("claim", "worth", "expected"),
    [
        ("holds", "minor", "correct_minor"),
        ("partly", "valuable", "partly_correct"),
        ("fails", "valuable", "incorrect"),
        ("cannot_tell", "minor", "unverifiable"),
    ],
)
def test_worth_never_rescues_a_claim_that_does_not_hold(change, claim, worth, expected):
    model = Model({"claim": claim, "worth": worth, "reason": ""})
    assert grade_comment(COMMENT, change, PIN, ROUTE, model)["grade"] == expected


def test_a_malformed_reply_is_returned_for_another_try(change):
    model = Model(
        "Sure!", {"claim": "maybe"}, "```json\n" + json.dumps(HOLDS) + "\n```"
    )
    assert grade_comment(COMMENT, change, PIN, ROUTE, model)["replies"] == 3


def test_a_grader_that_never_decides_is_an_error_not_a_grade(change):
    model = Model(read({"tool": "search", "pattern": "x"}))
    with pytest.raises(ValueError, match="no grade"):
        grade_comment(COMMENT, change, PIN, ROUTE, model)
    assert len(model.sent) == MAX_REPLIES
    assert "last reply" in model.sent[-1]


def job(change, keep, comments=1, monkeypatch=None):
    monkeypatch.setattr(grade.mirrors, "remove_worktree", lambda mirror, tree: None)
    return grade.Job(
        "octo/widget", "job", lambda tree: (tree, change), ((COMMENT, keep),) * comments
    )


@pytest.mark.parametrize(("usage", "kept"), [(True, 3), (False, 1)])
def test_grading_stops_at_the_spending_limit(
    change, tmp_path, monkeypatch, usage, kept
):
    monkeypatch.setattr(grade, "WORKSPACE", tmp_path / "workspace")
    verdicts = []
    # Each reply costs $0.20, so the third one passes the limit. A reply without a price
    # stops the run at once.
    meter = grade.Meter(0.50, Model(HOLDS, usage=usage))
    jobs = [job(change, verdicts.append, 5, monkeypatch)]
    assert grade.grade_jobs(jobs, PIN, ROUTE, meter) == 5 - kept
    assert len(verdicts) == kept


def test_grades_sit_beside_the_packet_and_resume(
    score_case, change, tmp_path, monkeypatch
):
    monkeypatch.setattr(grade, "WORKSPACE", tmp_path / "workspace")
    monkeypatch.setattr(grade, "_reviewed", lambda meta: lambda tree: (tree, change))
    monkeypatch.setattr(grade.mirrors, "remove_worktree", lambda mirror, tree: None)
    ref = ScoreRef(**score_case.execute()["score_ref"])
    # A packet belongs under runs/RUN/scores/EPOCH/SCORE.
    path = score_case.run / "scores" / ref.epoch_id / ref.score_id
    first, *rest = load_packet(path).candidates
    verdict = grade_comment(COMMENT, change, PIN, ROUTE, Model(HOLDS))
    store.save(load_packet(path), PIN, first, verdict)
    assert store.grade_counts(load_packet(path), PIN) is None

    wrong = Model({"claim": "fails", "worth": "minor", "reason": "guarded"})
    meter = grade.Meter(100, wrong)
    assert grade.grade_jobs(grade.packet_jobs(path, PIN), PIN, ROUTE, meter) == 0
    assert len(wrong.sent) == len(rest)
    assert not any("golden" in text or "known bug" in text for text in wrong.sent)
    counts = store.grade_counts(load_packet(path), PIN)
    assert (counts["correct_valuable"], counts["incorrect"]) == (1, len(rest))


def test_labelled_comments_reach_the_grader_without_their_labels():
    row = {
        "instance_id": "octo__widget-7#perturb-negation",
        "judged_entry_id": 2,
        "repo": "octo/widget",
        "pull_request": {
            "title": "Add an average",
            "base_commit": "b" * 40,
            "patch_to_review": "diff",
        },
        "code_review": [
            {"id": 1, "body": "another comment"},
            {"id": 2, "body": "wrong claim", "review_path": "a.py", "diff_hunk": "@@"},
        ],
        "source": "perturbation",
        "trustworthy": False,
    }
    kept = []
    (found,) = grade.labelled_jobs([row], 5, lambda r, v: kept.append((r, v)))
    ((comment, keep),) = found.comments
    assert (comment.text, comment.path) == ("wrong claim", "a.py")
    assert "perturb" not in repr((found.repo, found.name, comment))
    keep("verdict")
    assert kept == [(row, "verdict")]


@pytest.mark.parametrize(
    ("section", "path", "expected"),
    [
        ("a/a.py b/a.py\n@@ -1,1 +1,1 @@\n-old\n+new", "a.py", "new\n"),
        ("a/b.py b/b.py\n@@ -0,0 +1,1 @@\n+new", "b.py", "new\n"),
        ("a/a.py b/a.py\n@@ -1,1 +0,0 @@\n-old", "a.py", None),
        ("a/a.py b/c.py\n@@ -1,1 +1,1 @@\n-old\n+new", "c.py", "new\n"),
        (
            "a/x.png b/x.png\ndiff --git a/a.py b/a.py\n@@ -1 +1 @@\n-old\n+new",
            "a.py",
            "new\n",
        ),
    ],
)
def test_a_labelled_patch_without_file_headers_still_applies(
    git_repo, monkeypatch, section, path, expected
):
    root, git = git_repo
    (root / "a.py").write_text("old\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-qm", "base")
    monkeypatch.setattr(grade.mirrors, "ensure_pinned", lambda *args: root)
    monkeypatch.setattr(grade.mirrors, "make_worktree", lambda *args, **kwargs: None)
    grade._patched("octo/widget", git("rev-parse", "HEAD"), f"diff --git {section}")(
        root
    )
    found = root / path
    assert (found.read_text(encoding="utf-8") if found.exists() else None) == expected


def test_agreement_counts_partly_correct_as_wrong_and_unverifiable_as_a_miss():
    result = grade.agreement(
        [
            (True, "correct_valuable"),
            (True, "correct_minor"),
            (True, "incorrect"),
            (False, "partly_correct"),
            (False, "incorrect"),
            (False, "unverifiable"),
        ]
    )
    assert result["accuracy"] == pytest.approx(4 / 6)
    assert result["right_comments_called_right"] == pytest.approx(2 / 3)
    assert result["wrong_comments_called_wrong"] == pytest.approx(2 / 3)
    # Five decided pairs: 4 agree, and chance alone would give 0.6 * 0.4 + 0.4 * 0.6.
    assert result["kappa"] == pytest.approx((0.8 - 0.48) / 0.52)
