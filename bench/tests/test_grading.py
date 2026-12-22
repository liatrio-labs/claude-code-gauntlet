"""The comment grader: what it may read, what it may spend, and how its grades are kept."""

import json
import re
import urllib.error

import pytest
from gauntlet.delivery.compose import BRAND_TRAILER

from bench import grade, results
from bench.grader import store
from bench.grader.grade import MAX_REPLIES, MAX_REQUESTS, Change, Comment, grade_comment
from bench.runner.epochs import load_epoch
from bench.runner.judges import Route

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


def test_one_reply_cannot_ask_for_unlimited_reading(change):
    model = Model(read(*[{"tool": "search", "pattern": "x"}] * 100), HOLDS)
    grade_comment(COMMENT, change, PIN, ROUTE, model)
    assert model.sent[1].count("<result") == MAX_REQUESTS


def test_a_grader_that_never_decides_is_an_error_not_a_grade(change):
    model = Model(read({"tool": "search", "pattern": "x"}))
    with pytest.raises(ValueError, match="no grade"):
        grade_comment(COMMENT, change, PIN, ROUTE, model)
    assert len(model.sent) == MAX_REPLIES
    assert "last reply" in model.sent[-1]


def test_a_review_is_graded_at_its_commit_after_the_pull_request_moved(
    pinned, tmp_path, monkeypatch
):
    monkeypatch.setattr(grade, "WORKSPACE", tmp_path / "workspace")
    # A pull request of the first set, which a new run would refuse once it had moved.
    meta = {k: v for k, v in pinned.items() if k != "checkout"}
    _, change = grade._reviewed(meta)(tmp_path / "tree")
    assert "a.py:2:two" in change.search("two")
    assert "+two" in change.show_diff("a.py")


def job(change, keep, comments=1, monkeypatch=None):
    monkeypatch.setattr(grade.mirrors, "remove_worktree", lambda mirror, tree: None)
    return grade.Job(
        "octo/widget", "job", lambda tree: (tree, change), ((COMMENT, keep),) * comments
    )


@pytest.mark.parametrize(("usage", "kept"), [(True, 3), (False, 5)])
def test_grading_stops_at_the_spending_limit(
    change, tmp_path, monkeypatch, usage, kept
):
    monkeypatch.setattr(grade, "WORKSPACE", tmp_path / "workspace")
    verdicts = []
    # Each reply costs $0.20, so the third one passes the limit. Replies without a price
    # stop the run after five.
    meter = grade.Meter(0.50, Model(HOLDS, usage=usage))
    jobs = [job(change, verdicts.append, 8, monkeypatch)]
    assert grade.grade_jobs(jobs, PIN, ROUTE, meter) == 8 - kept
    assert len(verdicts) == kept
    # What is left is not even checked out.
    unreachable = grade.Job("octo/widget", "next", None, jobs[0].comments)
    assert grade.grade_jobs([unreachable], PIN, ROUTE, meter) == 8


def test_replies_that_never_arrive_stop_the_run_but_refusals_do_not(
    change, tmp_path, monkeypatch
):
    monkeypatch.setattr(grade, "WORKSPACE", tmp_path / "workspace")

    def failed(status):
        return urllib.error.HTTPError("https://judge.invalid", status, "", {}, None)

    # A gateway can give up on a reply that the provider still charges for.
    for error, sent in (
        (TimeoutError("timed out"), 5),
        (failed(504), 5),
        (failed(429), 8),
    ):
        calls = []

        def send(*args, error=error, calls=calls):
            calls.append(args)
            raise error

        jobs = [job(change, None, 8, monkeypatch)]
        assert grade.grade_jobs(jobs, PIN, ROUTE, grade.Meter(1, send)) == 8
        assert len(calls) == sent


@pytest.mark.parametrize("limit", ["nan", "inf", "0", "-1"])
def test_the_spending_limit_must_be_an_amount(capsys, limit):
    with pytest.raises(SystemExit):
        grade.main(["run", "r", f"--max-usd={limit}"])
    assert "must be a positive amount" in capsys.readouterr().err


def test_grading_a_run_resumes_and_never_names_the_reviewer(
    scored_run, score_case, change, tmp_path, monkeypatch
):
    payload = json.loads(score_case.payload.read_text(encoding="utf-8"))
    for comment in payload["payload"]["comments"]:
        comment["body"] += f"\n\n{BRAND_TRAILER}"
    score_case.payload.write_text(json.dumps(payload), encoding="utf-8")
    scored_run("r", [score_case.url], {PIN: (0,)})
    monkeypatch.setattr(grade, "WORKSPACE", tmp_path / "workspace")
    monkeypatch.setattr(grade, "_reviewed", lambda meta: lambda tree: (tree, change))
    monkeypatch.setattr(grade.mirrors, "remove_worktree", lambda mirror, tree: None)

    packet, _ = results.scored("r", PIN, tmp_path / "runs")
    first, *rest = packet.candidates
    assert BRAND_TRAILER in first.text
    verdict = grade_comment(COMMENT, change, PIN, ROUTE, Model(HOLDS))
    store.of_packet(packet, PIN).save(first.candidate_id, verdict)
    assert store.grade_counts(packet, PIN) is None

    wrong = Model({"claim": "fails", "worth": "minor", "reason": "guarded"})
    meter = grade.Meter(100, wrong)
    assert grade.grade_jobs(grade.packet_jobs(packet, PIN), PIN, ROUTE, meter) == 0
    assert len(wrong.sent) == len(rest)
    known = [b.comment for b in load_epoch().bugs if b.pr_url == score_case.url]
    for text in wrong.sent:
        assert "Gauntlet" not in text
        assert not any(bug in text for bug in known)
    counts = store.grade_counts(packet, PIN)
    assert (counts["correct_valuable"], counts["incorrect"]) == (1, len(rest))


def test_labelled_comments_reach_the_grader_without_their_labels(tmp_path):
    row = {
        "instance_id": "octo__widget-7#perturb-negation",
        "judged_entry_id": 2,
        "repo": "octo/widget",
        "pull_request": {"title": "Add an average", "base_commit": "b" * 40},
        "code_review": [
            {"type": "commit", "sha": "c" * 40},
            {"type": "inline", "id": 1, "body": "another comment"},
            {
                "type": "inline",
                "id": 2,
                "body": "wrong claim",
                "review_path": "a.py",
                "diff_hunk": "@@",
            },
        ],
        "source": "perturbation",
        "trustworthy": False,
    }
    grades = store.Grades(tmp_path, PIN)
    (found,) = grade.labelled_jobs([row], grades)
    ((comment, keep),) = found.comments
    assert (comment.text, comment.path) == ("wrong claim", "a.py")
    assert "perturb" not in repr((found.repo, found.name, comment))
    keep({"grade": "incorrect"})
    assert list(grade.labelled_jobs([row], grades)) == []


def test_a_labelled_comment_is_graded_on_the_code_it_was_written_about(
    git_repo, monkeypatch, tmp_path
):
    root, git = git_repo

    def commit(name, text):
        (root / "a.py").write_text(text, encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", name)
        return git("rev-parse", "HEAD")

    fork = commit("fork", "x = 1\n")
    commented, answered = commit("one", "x = 2\n"), commit("two", "x = 3\n")
    git("checkout", "-q", fork)
    base = commit("later on the base branch", "x = 4\n")
    monkeypatch.setattr(grade, "WORKSPACE", tmp_path / "workspace")
    monkeypatch.setattr(grade.mirrors, "ensure_pinned", lambda *args: root)
    row = {
        "instance_id": "octo__widget-7",
        "judged_entry_id": 5,
        "repo": "octo/widget",
        "pull_request": {"title": "t", "base_commit": base},
        "code_review": [
            {"type": "commit", "sha": commented},
            {"type": "inline", "id": 5, "body": "x should be 3"},
            {"type": "commit", "sha": answered},
        ],
    }
    (job,) = grade.labelled_jobs([row], store.Grades(tmp_path / "grades", PIN))
    with grade._checked_out(job) as change:
        assert (change.tree / "a.py").read_text(encoding="utf-8") == "x = 2\n"
        assert "-x = 1\n+x = 2\n" in change.diff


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
    one_label = grade.agreement([(True, "incorrect"), (True, "correct_minor")])
    assert one_label["kappa"] is grade.agreement([])["kappa"] is None
    # Five decided pairs: 4 agree, and chance alone would give 0.6 * 0.4 + 0.4 * 0.6.
    assert result["kappa"] == pytest.approx((0.8 - 0.48) / 0.52)
