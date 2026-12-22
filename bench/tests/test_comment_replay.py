"""Smoke tests at the stored-score and CLI boundaries."""

import json
import subprocess

import pytest

from bench.runner.comment_replay import main
from bench.runner.epochs import load_epoch

URL = "https://github.com/o/r/pull/"


def verdict(consequence="present_failure"):
    return {
        "claim": "confirmed",
        "consequence": consequence,
        "justification": "inspected",
        **({"latent_condition": "a new caller"} if consequence == "latent" else {}),
    }


def finding(
    name,
    *,
    title=None,
    agent="bug-detector",
    consequence="present_failure",
    severity="low",
    lead=None,
    members=None,
    path=None,
):
    return {
        "id": name,
        "title": title or name,
        "agent": agent,
        "file": path or f"{name}.py",
        "line_start": 1,
        "severity": severity,
        "verdict": verdict(consequence),
        "validator_verdict": verdict(consequence),
        "delivery_group": {
            "issue_key": f"issue:{lead or name}",
            "lead_id": lead or name,
            "finding_ids": members or [name],
        },
    }


def candidate(name, *, text=None, trace=None, path=None):
    return {
        "candidate_id": name,
        "path": path or f"{name}.py",
        "text": text or f"**[LOW] {name}** logs [CRITICAL]",
        "source_trace_ids": [f"trace:{trace}"] if trace else [],
    }


def review(
    number,
    findings,
    *,
    candidates=None,
    matches=None,
    buckets=None,
    trace=False,
    removed=(),
):
    return {
        "number": number,
        "findings": findings,
        "candidates": candidates
        if candidates is not None
        else [candidate(f["id"], trace=f["id"] if trace else None) for f in findings],
        "matches": matches or {},
        "buckets": buckets or {},
        "trace": trace,
        "removed": removed,
    }


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


@pytest.fixture
def scored_run(tmp_path):
    def build(name, reviews, *, judge=None):
        run = tmp_path / name
        judge = judge or load_epoch().judge_pin
        packet = run / "scores" / "epoch" / judge
        candidates, observations, adjudications, bindings = [], [], [], {}
        for r in reviews:
            number = r["number"]
            url = f"{URL}{number}"
            ids = {}
            for i, c in enumerate(r["candidates"]):
                cid = f"{number}:{c['candidate_id']}"
                ids[c["candidate_id"]] = cid
                candidates.append({**c, "pr_url": url, "index": i, "candidate_id": cid})
            for bug, matches in r["matches"].items():
                observations.append(
                    {
                        "pr_url": url,
                        "bug_id": bug,
                        "category": "bug",
                        "matches": [
                            {"candidate_id": ids[c], "kind": kind}
                            for c, kind in matches
                        ],
                    }
                )
            observations.append(
                {"pr_url": url, "bug_id": "style", "category": "style", "matches": []}
            )
            adjudications.extend(
                {"candidate_id": ids[c], "bucket": bucket}
                for c, bucket in r["buckets"].items()
            )
            if r["findings"] is None:
                continue
            pr = run / f"pr-o-r-{number}"
            post = {"findings": r["findings"]}
            write(pr / "code-gauntlet-post-review-sha.json", post)
            write(
                pr / "code-gauntlet-findings-sha.json", [*r["findings"], *r["removed"]]
            )
            if r["trace"]:
                write(packet / f"{number}.json", post)
                write(
                    packet / f"{number}-trace.json",
                    {
                        "versions": [
                            {"trace_id": f"trace:{f['id']}", "finding": f}
                            for f in r["findings"]
                        ]
                    },
                )
                bindings[url] = {
                    "delivery": {"selected_path": f"{number}.json"},
                    "trace_path": f"{number}-trace.json",
                }
        score = {
            "metadata": {"ts": "2026-12-22", "profile": "core"},
            "manifest": {
                "requested_pr_urls": [f"{URL}{r['number']}" for r in reviews],
                "evaluator": {"judge_pin": judge, "temperature": None},
            },
            "candidates": candidates,
            "observations": observations,
            "adjudications": adjudications,
        }
        write(packet / "scores.json", score)
        write(packet / "stage_trace_bindings.json", bindings)
        write(packet / "complete.json", {})
        return str(run)

    return build


def report(capsys, *args):
    assert main([*args, "--json"]) == 0
    return json.loads(capsys.readouterr().out)


def test_ranking_relabels_and_moves_a_dedup_sibling_into_the_cut(scored_run, capsys):
    findings = [
        *[finding(f"a{i}", consequence="latent") for i in range(4)],
        finding("z"),
        finding("direct", consequence="latent"),
    ]
    r = review(
        1,
        findings,
        trace=True,
        matches={"bug": [("direct", "direct"), ("z", "dedup_sibling")]},
    )
    result = report(capsys, scored_run("run", [r]))["pooled"]
    assert result["as_posted"]["kept"] == {"4": 0, "5": 1, "8": 1, "all": 1}
    assert result["this_checkout"]["kept"] == {"4": 1, "5": 1, "8": 1, "all": 1}
    assert result["as_posted"]["severity"]["low"] == {"comments": 6, "matched": 2}
    assert result["this_checkout"]["severity"]["medium"] == {
        "comments": 1,
        "matched": 1,
    }


def test_ranking_keeps_the_stored_lead(scored_run, capsys):
    findings = [
        finding("lead", consequence="artifact_defect", members=["lead", "member"]),
        finding("member", lead="lead", members=["lead", "member"]),
        finding("solo"),
    ]
    r = review(
        1,
        findings,
        candidates=[candidate("lead"), candidate("solo")],
        matches={"bug": [("solo", "direct")]},
    )
    result = report(capsys, scored_run("run", [r]), "--top", "1")["pooled"]
    assert result["replay"]["caught"] == 1


def test_title_fallback_breaks_ties_by_path_and_leaves_ambiguous_and_reused_groups_untraced(
    scored_run, capsys
):
    a = finding("a", title="A & B", path="a.py")
    b = finding("b", title="A & B", path="b.py")
    c = finding("c", title="C & D")
    c["verdict"]["comment"] = {"title": "E & F"}
    findings = [a, b, c]
    candidates = [
        candidate("ambiguous", text="A &amp; B"),
        candidate("path", text="A &amp; B", path="b.py"),
        candidate("via-verdict", text="E &amp; F"),
        candidate("repeat", text="E &amp; F"),
        candidate("missing", text="unrelated"),
    ]
    r = review(
        1,
        findings,
        candidates=candidates,
        buckets={"path": "noise", "via-verdict": "valid_extra"},
    )
    result = report(capsys, scored_run("run", [r]), "--top", "0")["pooled"]
    assert result["as_posted"]["untraced"] == 3
    assert result["replay"]["comments"] == 3
    assert result["replay"]["noise"] == result["replay"]["valid_extra"] == 0


def test_trace_takes_precedence_over_title_and_reserves_the_group(scored_run, capsys):
    findings = [finding("a", title="Same"), finding("b", title="Same")]
    candidates = [
        candidate("fuzzy", text="Same"),
        candidate("linked", text="Other", trace="a"),
    ]
    r = review(1, findings, candidates=candidates, trace=True)
    result = report(capsys, scored_run("run", [r]))["pooled"]
    assert result["this_checkout"]["untraced"] == 0


def test_reviewers_recompute_agreement_before_bar_and_mark_removed_lead(
    scored_run, capsys
):
    findings = [
        finding("a", agent="security", members=["a", "b", "c"]),
        finding("b", agent="bug-detector", lead="a", members=["a", "b", "c"]),
        finding("c", agent="other", lead="a", members=["a", "b", "c"]),
        finding("d", agent="security", members=["d", "e"]),
        finding("e", agent="bug-detector", lead="d", members=["d", "e"]),
    ]
    r = review(
        1,
        findings,
        candidates=[candidate("a"), candidate("d")],
        matches={"bug": [("a", "direct"), ("d", "dedup_sibling")]},
        buckets={"d": "noise"},
    )
    run = scored_run("run", [r])
    result = report(
        capsys, run, "--reviewers", "bug-detector,other", "--bar", '[{"agents":2}]'
    )["pooled"]["replay"]
    assert (result["caught"], result["comments"], result["approximate"]) == (1, 1, 1)


def test_top_uses_checkout_rank_and_reports_judgments(scored_run, capsys):
    findings = [finding("a", consequence="latent"), finding("z"), finding("extra")]
    r = review(
        1,
        findings,
        buckets={"a": "noise", "extra": "valid_extra"},
        matches={"bug": [("z", "direct")]},
    )
    result = report(capsys, scored_run("run", [r]), "--top", "2")["pooled"]["replay"]
    assert (
        result["caught"],
        result["comments"],
        result["noise"],
        result["valid_extra"],
    ) == (1, 2, 0, 1)


def test_ignore_challenge_drops_challenge_only_issue_and_counts_restoration(
    scored_run, capsys
):
    lost = finding("lost")
    lost["validator_verdict"] = verdict("comment_defect")
    lost["challenge_verdict"] = lost["verdict"]
    restored = finding("restored")
    restored["verdict"] = restored["challenge_verdict"] = verdict("comment_defect")
    r = review(
        1,
        [lost, finding("kept")],
        removed=[restored],
        matches={"bug": [("lost", "direct")]},
        buckets={"kept": "valid_extra"},
    )
    result = report(capsys, scored_run("run", [r]), "--ignore-challenge")["pooled"][
        "replay"
    ]
    assert (result["caught"], result["comments"], result["unjudged_restored"]) == (
        0,
        1,
        1,
    )


def test_lane_replaces_missing_and_scored_reviews_and_pool_counts_lanes(
    scored_run, capsys
):
    first = scored_run(
        "first", [review(1, None, candidates=[]), review(2, [finding("a")])]
    )
    second = scored_run(
        "second",
        [
            review(1, [finding("b")], matches={"bug": [("b", "direct")]}),
            review(2, [finding("c")], buckets={"c": "noise"}),
        ],
    )
    result = report(capsys, f"{first},{second}", second)
    assert [r["replay"]["comments"] for r in result["lanes"]] == [2, 2]
    assert result["pooled"]["replay"]["caught"] == 2
    assert result["pooled"]["replay"]["noise"] == 2
    with pytest.raises(ValueError, match="missing delivery artifacts"):
        main([first])


def test_each_judge_is_counted_apart(scored_run, capsys):
    run = scored_run(
        "run", [review(1, [finding("a")], matches={"bug": [("a", "direct")]})]
    )
    scored_run(
        "run", [review(1, [finding("a")], buckets={"a": "noise"})], judge="second"
    )
    assert report(capsys, run)["pooled"]["replay"]["caught"] == 1
    second = report(capsys, run, "--judge", "second")["pooled"]["replay"]
    assert (second["caught"], second["noise"]) == (0, 1)
    with pytest.raises(ValueError, match="no third score"):
        main([str(run), "--judge", "third"])


def test_a_misspelled_reviewer_is_refused(scored_run, capsys):
    run = scored_run("run", [review(1, [finding("a")])])
    with pytest.raises(SystemExit):
        main([str(run), "--reviewers", "bug-detector, bug-detecter"])
    assert "['bug-detecter']" in capsys.readouterr().err


def test_a_bar_the_pipeline_would_refuse_is_refused(scored_run, capfd):
    run = scored_run("run", [review(1, [finding("a")])])
    with pytest.raises(subprocess.CalledProcessError):
        main([str(run), "--bar", '[{"consequences":["present_failures"]}]'])
    assert "invalid --bar" in capfd.readouterr().err


def test_a_run_with_no_score_is_refused(tmp_path):
    with pytest.raises(ValueError, match=r"no .* score"):
        main([str(tmp_path)])
