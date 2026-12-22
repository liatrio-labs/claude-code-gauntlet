"""Published figures come from the stored scores of the runs a release lists."""

from dataclasses import replace
from types import SimpleNamespace

import pytest

from bench import release_scores
from bench.runner import score
from bench.runner.epochs import DEFAULT_ROOT, load_epoch, read_json

EPOCH = load_epoch()
CONTAMINATION = read_json(DEFAULT_ROOT / "contamination.json")


@pytest.fixture
def scored_run(score_case, tmp_path):
    """Score a run whose every PR has three comments, the first matching bugs ``hits``."""

    def build(run_id, urls, hits):
        run = tmp_path / "runs" / run_id
        (run / "state").mkdir(parents=True)
        for index, url in enumerate(urls):
            score._write_json(run / f"state/{index}.json", {"url": url, "status": "ok"})
            pr = run / score.io.pr_dir_name({"url": url})
            pr.mkdir()
            for name in ("post-review-payload.json", "diff.patch"):
                (pr / name).write_bytes((score_case.payload.parent / name).read_bytes())
        score._write_json(run / "run.json", {"run_id": run_id, "urls": list(urls)})
        for judge, matched in hits.items():
            replace(
                score_case, run=run, hits={"*": matched}, ledger=tmp_path / "ledger"
            ).execute(judge=judge)

    return build


def _release(*lanes):
    return {"pooled": SimpleNamespace(lanes=lanes)}


def test_a_later_run_replaces_the_prs_it_reviewed_again(scored_run, tmp_path):
    judge, gate = EPOCH.judge_pin, sorted(EPOCH.subsets["gate"])
    scored_run("first", gate, {judge: (0,)})
    scored_run("again", gate[:1], {judge: ()})
    lanes = release_scores.lane_packets(
        (("first",), ("first", "again")), EPOCH.epoch_id, judge, tmp_path / "runs"
    )
    assert [lane[gate[0]].run_id for lane in lanes] == ["first", "again"]
    metrics = release_scores.pooled_metrics(lanes, EPOCH, CONTAMINATION)
    first, second = (
        int(value.rstrip("%").replace(".", "")) for value in metrics["full"][0]
    )
    assert second < first
    found, total = map(int, metrics["full"][2].split("/"))
    assert total == 2 * 66 and metrics["full"][1] == f"{100 * found / total:.1f}%"
    assert metrics["comments"] == (("3.0", "3.0"), "3.0", None)
    with pytest.raises(ValueError, match="lacks 14 PR"):
        release_scores.pooled_metrics(
            release_scores.lane_packets(
                (("again",),), EPOCH.epoch_id, judge, tmp_path / "runs"
            ),
            EPOCH,
            CONTAMINATION,
        )


def test_disagreements_list_each_bug_only_one_judge_matched(
    scored_run, score_case, tmp_path, capsys
):
    hits = {EPOCH.judge_pin: (0, 1), EPOCH.cross_check_pin: (0,)}
    scored_run("run", [score_case.url], hits)
    options = {"runs_root": tmp_path / "runs", "release": _release(("run",))}
    assert release_scores.main(["--disagreements"], **options) == 0
    out = capsys.readouterr().out
    bugs = [b for b in EPOCH.bugs if b.pr_url == score_case.url]
    assert out.count("Known bug: ") == 1 and bugs[1].comment in out
    assert f"- {EPOCH.judge_pin}: matched" in out
    assert f"- {EPOCH.cross_check_pin}: no match" in out


def test_an_unscored_judge_is_an_error_not_a_partial_table(
    scored_run, score_case, tmp_path, capsys
):
    scored_run("run", [score_case.url], {EPOCH.judge_pin: (0,)})
    options = {"runs_root": tmp_path / "runs", "release": _release(("run",))}
    assert release_scores.main([], **options) == 2
    captured = capsys.readouterr()
    assert f"run has no {EPOCH.cross_check_pin} score" in captured.err
    assert not captured.out


def test_an_epoch_with_one_judge_pools_but_has_no_disagreements(
    scored_run, score_case, tmp_path, capsys, monkeypatch
):
    scored_run("run", [score_case.url], {EPOCH.judge_pin: (0,)})
    monkeypatch.setattr(
        release_scores, "load_epoch", lambda: replace(EPOCH, cross_check_pin=None)
    )
    options = {"runs_root": tmp_path / "runs", "release": _release(("run",))}
    assert release_scores.main(["--disagreements"], **options) == 2
    assert "no second judge" in capsys.readouterr().err


def test_judges_that_scored_different_attempts_are_not_compared(
    scored_run, score_case, tmp_path, capsys
):
    scored_run("run", [score_case.url], {EPOCH.judge_pin: (0,)})
    run = tmp_path / "runs/run"
    payload = next(run.glob("pr-*/post-review-payload.json"))
    retried = read_json(payload)
    retried["payload"]["comments"].pop()
    score._write_json(payload, retried)
    replace(score_case, run=run, hits={"*": (0,)}, ledger=tmp_path / "ledger").execute(
        judge=EPOCH.cross_check_pin
    )
    options = {"runs_root": tmp_path / "runs", "release": _release(("run",))}
    assert release_scores.main(["--disagreements"], **options) == 2
    error = capsys.readouterr().err
    assert "the judges scored different reviews of " + score_case.url in error
