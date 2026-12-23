"""Comparison reviewers and pinned pull requests, driven through the run loop."""

import json
import os
import sys

import pytest
from gauntlet.forge import GitHub, PullRefs, PullView, ReviewTarget, parse_pr_url

from bench import run
from bench.runner import anchors, invoke, mirrors, pinned_gh
from bench.runner.checkpoint import Checkpoint
from bench.runner.contracts import ANCHORS
from bench.runner.epochs import load_epoch

SECOND_SET = "aacr-v1"
FINDING = {
    "file": "a.py",
    "line": 2,
    "summary": "Divides by zero",
    "failure_scenario": "An empty list reaches the average.",
}
# Records how it was called and what its gh says, then prints the envelope it was given.
FAKE_CLAUDE = """#!{python}
import json, os, subprocess, sys
def gh(*args):
    done = subprocess.run(["gh", *args], capture_output=True, text=True)
    return [done.returncode, done.stdout]
with open({log!r}, "w") as log:
    json.dump({{
        "argv": sys.argv[1:],
        "prompt": sys.stdin.read(),
        "head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "view": gh("pr", "view", "7", "--json", "headRefOid,title,body"),
        "comments": gh("api", "repos/octo/widget/issues/7/comments"),
        "token": os.environ.get("GH_TOKEN"),
        "logins": [os.environ.get(k) for k in ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY")],
    }}, log)
answer = open({envelope!r}).read()
print(answer)
sys.exit(json.loads(answer).get("exit", 0))
"""


def script(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(0o755)


# The author finished the title and description after opening, and rewrote both after review.
EDITED = {
    "createdAt": "2025-01-01T11:00:00Z",
    "userContentEdits": {
        "nodes": [
            {"editedAt": "2025-01-03T00:00:00Z", "diff": "Fixed the crash"},
            {"editedAt": "2025-01-01T12:20:00Z", "diff": "why"},
            {"editedAt": "2025-01-01T11:00:00Z", "diff": ""},
        ]
    },
    "timelineItems": {
        "nodes": [
            {"createdAt": "2025-01-01T11:30:00Z", "previousTitle": "Draft"},
            {"createdAt": "2025-01-03T00:00:00Z", "previousTitle": "Add two"},
            {"createdAt": "2025-01-04T00:00:00Z", "previousTitle": "Fix crash"},
        ]
    },
}


@pytest.fixture
def review(tmp_path, pinned, monkeypatch):
    """Run one anchor over the pinned pull request with a fake claude."""
    url = "https://github.com/octo/widget/pull/7"
    monkeypatch.setattr(run, "MIRRORS_DIR", tmp_path / "mirrors")
    real_bin, log, envelope = tmp_path / "bin", tmp_path / "log", tmp_path / "envelope"
    script(real_bin / "gh", f"#!/bin/sh\ncat {tmp_path / 'pull.json'}\n")
    pull = {"title": "Fix the crash", "body": "Fixed the crash", **EDITED}
    commit = {"committedDate": "2025-01-01T12:00:00Z"}
    answer = {"data": {"repository": {"object": commit, "pullRequest": pull}}}
    (tmp_path / "pull.json").write_text(json.dumps(answer), encoding="utf-8")
    script(
        real_bin / "claude",
        FAKE_CLAUDE.format(python=sys.executable, log=str(log), envelope=str(envelope)),
    )
    monkeypatch.setenv("PATH", os.pathsep.join([str(real_bin), os.environ["PATH"]]))
    monkeypatch.setenv("GH_TOKEN", "operator-token")
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "test")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "metered")

    def go(anchor, answer):
        run_dir = tmp_path / "runs" / anchor
        run_dir.mkdir(parents=True)
        envelope.write_text(
            json.dumps({"type": "result", "is_error": False, **answer}),
            encoding="utf-8",
        )
        manifest = {"run_id": anchor, "anchor": anchor, "child_model": "some-model"}
        (run_dir / "run.json").write_text(json.dumps(manifest), encoding="utf-8")
        cp = Checkpoint(run_dir)
        run._run_prs(
            run_dir,
            [url],
            cp,
            {url: pinned},
            set(),
            60,
            anchor,
            {url: {"pr_title": "Add two"}},
            child_auth="subscription",
            child_effort="high",
        )
        pr_dir = run_dir / invoke.pr_dir_name({"url": url, **pinned})
        payload = pr_dir / "post-review-payload.json"
        return (
            cp.detail(url),
            json.loads(log.read_text(encoding="utf-8")),
            json.loads(payload.read_text(encoding="utf-8"))["payload"]["comments"]
            if payload.is_file()
            else None,
        )

    return go


def test_the_built_in_review_reviews_the_pinned_commit(review, pinned):
    detail, call, comments = review(
        "code-review", {"structured_output": {"findings": [FINDING]}}
    )
    assert (detail["status"], detail["reason"]) == ("ok", None)
    assert comments == [
        {
            "path": "a.py",
            "line": 2,
            "body": "Divides by zero\n\nAn empty list reaches the average.",
        }
    ]
    assert call["head"] == pinned["head_sha"]
    assert (
        call["prompt"]
        == f"/code-review high {pinned['base_sha']}...{pinned['head_sha']}"
    )
    assert call["argv"][-4:] == ["--model", "some-model", "--effort", "high"]
    schema = json.loads(call["argv"][call["argv"].index("--json-schema") + 1])
    assert set(schema["properties"]["findings"]["items"]["required"]) == set(FINDING)
    # The review sees the pinned head, no later comments, and no way to log in.
    assert json.loads(call["view"][1]) == {
        "headRefOid": pinned["head_sha"],
        "title": "Add two",
        "body": "why",
    }
    assert (call["comments"][0], call["token"]) == (1, None)
    # The metered key would outrank the subscription this run asked for.
    assert call["logins"] == ["test", None]


def test_the_built_in_review_answers_from_its_subagent(tmp_path):
    def transcript(session, *outputs, agent="agent-1", finished=9):
        path = tmp_path / "projects/-work" / session / f"subagents/{agent}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [{"type": "attachment"}, {"message": {"content": "a prompt"}}] + [
            {"message": {"content": [{"name": "StructuredOutput", "input": output}]}}
            for output in outputs
        ]
        path.write_text("\n".join(map(json.dumps, lines)), encoding="utf-8")
        os.utime(path, (finished, finished))

    transcript("other", {"findings": []})
    transcript("this", {"findings": []}, {"findings": [FINDING]}, {"findings": "x"})
    for helper in ("agent-0", "agent-2"):
        transcript("this", {"findings": []}, agent=helper, finished=5)
    read = anchors._code_review_comments
    (comment,) = read({"session_id": "this"}, tmp_path)
    assert (comment["path"], comment["line"]) == ("a.py", 2)
    assert read({"session_id": "missing"}, tmp_path) is None


@pytest.mark.parametrize(
    "output",
    [None, {"findings": None}, {"findings": [{"file": "a.py"}]}, {"findings": ["x"]}],
)
def test_a_built_in_review_without_usable_findings_fails(review, output):
    detail, _, comments = review("code-review", {"structured_output": output})
    assert (detail["status"], detail["reason"], comments) == (
        "failed",
        "code_review_output_unparseable",
        None,
    )


def test_a_built_in_review_that_tried_to_ask_a_question_is_not_an_empty_review(review):
    detail, _, comments = review(
        "code-review",
        {
            "structured_output": {"findings": []},
            "permission_denials": ["AskUserQuestion"],
        },
    )
    assert (detail["status"], comments) == ("invalid", None)


def test_a_description_whose_early_text_is_gone_is_left_out():
    later = {"editedAt": "2025-01-03T00:00:00Z", "diff": "Fixed the crash"}
    deleted = {"editedAt": "2025-01-01T11:00:00Z", "diff": None}
    pull = {**EDITED, "title": "now", "userContentEdits": {"nodes": [later, deleted]}}
    assert pinned_gh._as_reviewed(pull, "2025-01-01T12:00:00Z")["body"] == ""


def block(comments):
    return "```json\n" + json.dumps({"comments": comments}) + "\n```\n"


def test_the_naive_review_gets_the_diff_and_its_block_is_read(review):
    comment = {"path": "a.py", "line": 2, "body": "Bug"}
    detail, call, comments = review("naive", {"result": "Found:\n" + block([comment])})
    assert (detail["status"], comments) == ("ok", [comment])
    assert "+two" in call["prompt"]
    assert "END your final message" in call["prompt"]


def test_output_never_follows_a_link_the_review_planted(review, tmp_path, pinned):
    outside = tmp_path / "outside.txt"
    outside.write_text("mine", encoding="utf-8")
    pr = {"url": "https://github.com/octo/widget/pull/7", **pinned}
    raw = (
        tmp_path / "runs" / "naive" / invoke.pr_dir_name(pr) / ANCHORS["naive"].raw_name
    )
    claude = tmp_path / "bin" / "claude"
    claude.rename(claude.with_name("real-claude"))
    plant = f'ln -s "{outside}" "{raw}"'
    script(
        claude, f'#!/bin/sh\n{plant}\nexec "{claude.with_name("real-claude")}" "$@"\n'
    )
    detail, _, _ = review("naive", {"result": block([])})
    assert (detail["status"], raw.is_symlink()) == ("ok", False)
    assert outside.read_text(encoding="utf-8") == "mine"


def test_a_review_that_found_nothing_is_a_finished_review(review):
    detail, _, comments = review("naive", {"result": block([])})
    assert (detail["status"], comments) == ("ok", [])


GOOD = {"path": "a.py", "line": 1, "body": "good"}
FENCED = {"path": "a.py", "line": 3, "body": "Use ```python\nx = 1\n``` here"}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("No issues.\n" + block([]), []),
        (block([FENCED]), [FENCED]),
        (block([{"body": "b"}]), [{"body": "b"}]),
        (block([{"body": "first"}]) + "more\n" + block([GOOD]), [GOOD]),
        (block([GOOD]) + block(["not a comment"]), [GOOD]),
        ("just prose", None),
        (block(["a string"]), None),
        (block([{"path": "a.py", "line": 1}]), None),
        (block([{"body": "  "}]), None),
        (block([{"body": "b", "path": 5}]), None),
        (block([{"body": "b", "line": "3"}]), None),
        (block([{"body": "b", "line": True}]), None),
    ],
)
def test_naive_comments_come_from_the_last_well_formed_block(text, expected):
    assert anchors.extract_comments(text) == expected


@pytest.mark.parametrize(
    ("envelope", "reason"),
    [
        ({"is_error": True, "subtype": "success"}, "is_error(success)"),
        ({"result": "no block"}, "naive_output_unparseable"),
        ({"result": block([]), "exit": 3}, "exit_3"),
    ],
)
def test_a_failed_naive_review_says_why(review, envelope, reason):
    detail, _, _ = review("naive", envelope)
    assert (detail["status"], detail["reason"]) == ("failed", reason)


@pytest.fixture
def installed(tmp_path, pinned, monkeypatch):
    mirror = mirrors.ensure_pinned(
        "https://github.com/octo/widget.git",
        tmp_path / "mirrors",
        pinned["head_sha"],
        pinned["base_sha"],
    )
    tree = mirrors.make_worktree(
        mirror,
        pinned["head_sha"],
        pinned["base_sha"],
        pinned["base_sha"],
        tmp_path / "tree",
        None,
    )
    url = "https://github.com/octo/widget/pull/7"
    about = {"url": url, "title": "Add two", "body": "why", "worktree": str(tree)}
    pinned_gh.install(tmp_path / "gh", {**pinned, **about})
    env = dict(os.environ)
    pinned_gh.isolate(env, tmp_path / "gh")
    monkeypatch.setenv("PATH", env["PATH"])
    return tmp_path / "gh"


def test_the_pinned_gh_answers_every_call_the_plugin_makes(
    installed, pinned, monkeypatch
):
    forge, target = GitHub(), ReviewTarget("octo", "widget", 7)
    url = "https://github.com/octo/widget/pull/7"
    assert forge.pull(parse_pr_url("github", url)) == PullView(
        state="open",
        draft=False,
        url=url,
        head_sha=pinned["head_sha"],
        title="Add two",
        body="why",
        changes_count=None,
        base_branch="main",
    )
    # A review names the pull request by its bare number, as invoke.py's GH_REPO allows.
    monkeypatch.setenv("GH_REPO", "octo/widget")
    assert forge.pull(7) == forge.pull(parse_pr_url("github", url))
    names, _, _ = forge.file_names(target)
    assert [json.loads(line) for line in names.splitlines()] == ["a.py", "né w.py"]
    assert "+two" in forge.diff(target)[0]
    assert forge.review_entries(target).error is None
    refs = forge.pull_refs(target)
    assert refs == PullRefs(pinned["head_sha"], pinned["base_sha"])
    assert not (installed / "refused.log").exists()


@pytest.mark.parametrize(
    "args",
    [
        ["pr", "view", "7", "--json", "comments"],
        ["pr", "view", "8", "--json", "title"],
        ["pr", "view", "7", "--comments"],
        ["pr", "diff", "7", "--repo", "octo/other"],
        ["api", "repos/octo/widget/pulls/7/comments"],
        ["api", "-H", "Accept: text/html", "repos/octo/widget/pulls/7"],
        ["auth", "token"],
    ],
)
def test_the_pinned_gh_refuses_and_records_anything_else(installed, args, capfd):
    assert pinned_gh.main([str(installed / "pull.json"), *args]) == 1
    assert args[-1] in (installed / "refused.log").read_text(encoding="utf-8")


def refuses(capsys, *argv):
    with pytest.raises(SystemExit) as stop:
        run.parse_args(list(argv))
    assert stop.value.code == 2
    return capsys.readouterr().err


def test_the_second_set_runs_by_split_and_never_as_one(capsys):
    second = ["--golden-epoch", SECOND_SET]
    held_out = load_epoch(SECOND_SET).subsets["held-out"]
    args = run.parse_args([*second, "--tier", "held-out", "--limit", "40"])
    urls = run._target_urls(args.tier, epoch=run._run_epoch(args), limit=args.limit)
    assert urls == list(held_out[:40])
    assert "tuning, held-out" in refuses(capsys, *second, "--tier", "full")
    assert "held-out split" in refuses(capsys, *second, "--prs", held_out[0])
    first = ["--golden-epoch", load_epoch().epoch_id]
    assert "smoke, subset" in refuses(capsys, *first, "--tier", "held-out")
    # A tier names its own set.
    assert run._run_epoch(run.parse_args(["--tier", "tuning"])).epoch_id == SECOND_SET
    assert run._run_epoch(run.parse_args(["--tier", "full"])).epoch_id == first[1]
    assert "--limit" in refuses(capsys, "--tier", "smoke", "--limit", "2")


def test_a_run_records_its_set_and_a_resume_keeps_it(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(run, "RUNS_ROOT", tmp_path)
    flags = ["--anchor", "code-review", "--child-model", "m", "--child-effort", "low"]
    args = run.parse_args(
        ["--golden-epoch", SECOND_SET, "--tier", "tuning", "--limit", "1", *flags]
    )
    urls = list(load_epoch(SECOND_SET).subsets["tuning"][:1])
    (tmp_path / "r").mkdir()
    run._write_manifest(tmp_path / "r", "r", "tuning", urls, 60, args)
    manifest = json.loads((tmp_path / "r/run.json").read_text(encoding="utf-8"))
    recorded = ("epoch_id", "anchor", "tool", "child_model", "child_effort")
    assert [manifest[k] for k in recorded] == [
        SECOND_SET,
        "code-review",
        None,
        "m",
        "low",
    ]
    assert manifest["invocation"] == "headless:/code-review"
    assert anchors._STEPS.keys() == ANCHORS.keys()
    assert run._run_epoch(run.parse_args(["--resume", "r"])).epoch_id == SECOND_SET
    other = ["--resume", "r", "--golden-epoch", load_epoch().epoch_id]
    assert f"is on bug set {SECOND_SET}" in refuses(capsys, *other)


@pytest.mark.parametrize(
    "flags",
    [[], ["--child-model", "m"], ["--child-model", "inherit", "--child-effort", "low"]],
)
def test_the_built_in_review_needs_an_explicit_model_and_effort(capsys, flags):
    message = refuses(capsys, "--tier", "smoke", "--anchor", "code-review", *flags)
    assert "requires --child-model and --child-effort" in message
