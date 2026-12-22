"""The cut report counts known bugs in posted order and under this checkout's ranking."""

import json
import subprocess

import pytest

from bench.runner.epochs import load_epoch
from bench.runner.top_comments import main

URL = "https://github.com/o/r/pull/"


def finding(name, severity, consequence):
    verdict = {
        "claim": "confirmed",
        "consequence": consequence,
        "justification": "inspected",
    }
    if consequence == "latent":
        verdict["latent_condition"] = "a new caller"
    return {
        "id": name,
        "agent": "bug-detector",
        "file": f"{name}.py",
        "line_start": 1,
        "severity": severity,
        "verdict": verdict,
        "delivery_group": {
            "issue_key": f"issue:{name}",
            "lead_id": name,
            "finding_ids": [name],
        },
    }


@pytest.fixture
def scored_run(tmp_path):
    def build(name, reviews, judge=None):
        """Each review is (PR number, posted findings, names that matched, has evidence)."""
        run = tmp_path / name
        judge = judge or load_epoch().judge_pin
        packet = run / "scores" / "epoch" / judge
        packet.mkdir(parents=True)
        candidates, observations, bindings = [], [], {}
        for number, posted, matched, evidence in reviews:
            url = f"{URL}{number}"
            for index, f in enumerate(posted):
                candidates.append(
                    {
                        "candidate_id": f["id"],
                        "pr_url": url,
                        "index": index,
                        "text": f"**[{f['severity'].upper()}] {f['id']}** logs [CRITICAL]",
                        "source_trace_ids": [f"trace:{f['id']}"],
                    }
                )
            for bug in matched:
                observations.append(
                    {
                        "pr_url": url,
                        "bug_id": f"bug:{bug}",
                        "category": "bug",
                        "matches": [{"candidate_id": bug, "kind": "direct"}],
                    }
                )
            # Out-of-profile bugs stay out of the published denominator.
            observations.append(
                {"pr_url": url, "bug_id": "s", "category": "style", "matches": []}
            )
            if evidence:
                (packet / f"{number}.json").write_text(
                    json.dumps({"findings": posted}), encoding="utf-8"
                )
                versions = [
                    {"trace_id": f"trace:{f['id']}", "finding": f} for f in posted
                ]
                (packet / f"{number}-trace.json").write_text(
                    json.dumps({"versions": versions}), encoding="utf-8"
                )
                bindings[url] = {
                    "delivery": {"selected_path": f"{number}.json"},
                    "trace_path": f"{number}-trace.json",
                }
        score = {
            "metadata": {"profile": "core"},
            "manifest": {
                "requested_pr_urls": [f"{URL}{r[0]}" for r in reviews],
                "evaluator": {"judge_pin": judge},
            },
            "candidates": candidates,
            "observations": observations,
        }
        for file, data in (
            ("scores.json", score),
            ("stage_trace_bindings.json", bindings),
            ("complete.json", {}),
        ):
            (packet / file).write_text(json.dumps(data), encoding="utf-8")
        (run / "latest-score.json").write_text(
            json.dumps({"epoch_id": "epoch", "score_id": judge}), encoding="utf-8"
        )
        return str(run)

    return build


def report(capsys, *lanes):
    assert main([*lanes, "--json"]) == 0
    return json.loads(capsys.readouterr().out)


def test_a_present_failure_posted_low_moves_into_the_cut(scored_run, capsys):
    latent = [finding(f"a{i}", "low", "latent") for i in range(4)]
    review = [*latent, finding("z", "low", "present_failure")]
    result = report(capsys, scored_run("run", [(1, review, ["z"], True)]))
    assert result["as_posted"]["known_bugs"] == 1
    assert result["as_posted"]["kept"] == {"4": 0, "5": 1, "8": 1, "all": 1}
    assert result["this_checkout"]["kept"] == {"4": 1, "5": 1, "8": 1, "all": 1}
    assert result["as_posted"]["severity"]["low"] == {"comments": 5, "matched": 1}
    assert result["this_checkout"]["severity"]["medium"] == {
        "comments": 1,
        "matched": 1,
    }


def test_a_later_run_replaces_its_prs_and_missing_evidence_keeps_the_posted_order(
    scored_run, capsys
):
    row = [finding("a", "low", "latent"), finding("b", "low", "present_failure")]
    first = scored_run("first", [(1, row, [], True), (2, row, ["b"], False)])
    second = scored_run("second", [(1, row, ["a"], True)])
    result = report(capsys, f"{first},{second}")
    assert result["as_posted"]["reviews"] == 2
    assert result["as_posted"]["known_bugs"] == 2
    assert result["reviews_not_reranked"] == 1
    assert result["this_checkout"]["severity"]["low"]["comments"] == 3


def test_a_review_without_typed_verdicts_keeps_its_posted_order(scored_run, capsys):
    old = {**finding("a", "high", "latent"), "verdict": None}
    result = report(capsys, scored_run("run", [(1, [old], ["a"], True)]))
    assert result["reviews_not_reranked"] == 1
    assert result["this_checkout"] == result["as_posted"]


def test_a_ranking_failure_shows_what_node_reported(scored_run, capfd):
    broken = {**finding("a", "low", "latent"), "dimension": 1}
    with pytest.raises(subprocess.CalledProcessError):
        main([scored_run("run", [(1, [broken], [], True)])])
    assert "TypeError" in capfd.readouterr().err


def test_each_judge_is_counted_apart_whichever_scored_last(scored_run, capsys):
    row = [finding("a", "low", "latent")]
    scored_run("run", [(1, row, ["a"], True)])
    run = scored_run("run", [(1, row, [], True)], judge="second")
    assert report(capsys, run)["as_posted"]["known_bugs"] == 1
    assert report(capsys, run, "--judge", "second")["as_posted"]["known_bugs"] == 0
    with pytest.raises(ValueError, match="one score by third"):
        main([run, "--judge", "third"])


def test_a_run_with_no_score_is_refused(tmp_path):
    with pytest.raises(ValueError, match="expected one score"):
        main([str(tmp_path)])
