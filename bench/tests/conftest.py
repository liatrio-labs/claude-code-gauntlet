"""Benchmark-local pytest fixtures for adapter and real-poster tests."""

import pytest
from gauntlet.delivery import post

from bench.runner import isolation
from tests.support.forge import install_forge_factory


@pytest.fixture(autouse=True)
def open_disk(monkeypatch):
    """The stand-in Claude imports this repository, which a real sandbox closes."""
    monkeypatch.setattr(isolation, "SANDBOX", "/nonexistent/sandbox-exec")
    monkeypatch.setenv(isolation.OPT_OUT, "1")


@pytest.fixture
def git_repo(tmp_path):
    """A disposable local history, including real index and squash semantics."""
    import subprocess

    root = tmp_path / "git-fixture"
    root.mkdir()

    def git(*args):
        return subprocess.run(
            [
                "git",
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "-c",
                "core.hooksPath=/dev/null",
                *args,
            ],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        ).stdout.strip()

    git("init", "-q", "-b", "main")
    return root, git


@pytest.fixture
def pinned(tmp_path, git_repo, monkeypatch):
    """A pull request pinned one commit before the head its author ended on."""
    root, git = git_repo
    (root / "a.py").write_text("one\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-qm", "base")
    base = git("rev-parse", "HEAD")
    git("checkout", "-qb", "feature")
    (root / "a.py").write_text("one\ntwo\n", encoding="utf-8")
    (root / "né w.py").write_text("x\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-qm", "reviewed")
    head = git("rev-parse", "HEAD")
    git("commit", "-q", "--allow-empty", "-m", "pushed after the review")
    for key in ("allowFilter", "allowAnySHA1InWant"):
        git("config", f"uploadpack.{key}", "true")
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", f"url.file://{root}.insteadOf")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "https://github.com/octo/widget.git")
    return {
        "owner": "octo",
        "repo": "widget",
        "pr_number": 7,
        "head_sha": head,
        "base_sha": base,
        "base_ref": "main",
        "checkout": "commit",
    }


@pytest.fixture
def forge_factory(monkeypatch, request):
    factory = install_forge_factory(monkeypatch, post)
    if request.instance is not None:
        request.instance.forge_factory = factory
    return factory


@pytest.fixture
def score_case(tmp_path):
    from dataclasses import dataclass
    from pathlib import Path

    from bench.runner import score
    from bench.runner.epochs import DEFAULT_ROOT, load_epoch, read_json
    from bench.runner.validity import scoring_selection

    @dataclass(frozen=True, slots=True)
    class ScoreCase:
        run: Path
        ledger: Path
        url: str
        payload: Path
        calls: list
        hits: dict

        def execute(self, **kwargs):
            adjudicator = kwargs.pop(
                "adjudicator", lambda *args: {"bucket": "noise", "reason": "synthetic"}
            )
            return score.score_run(
                self.run,
                env=kwargs.pop("env", {"OPENAI_API_KEY": "synthetic"}),
                ledger_path=self.ledger,
                run_scorer=self.scorer,
                adjudicator=adjudicator,
                attempt_selection=kwargs.pop(
                    "attempt_selection", scoring_selection(self.run)
                ),
                **kwargs,
            )

        def scorer(self, pin, key, model_dir):
            self.calls.append(model_dir)
            golden = read_json(model_dir.parent / "benchmark_data.json")
            candidates = read_json(model_dir / "candidates.json")
            evaluations, groups = {}, {}
            for url, tools in candidates.items():
                for tool, entries in tools.items():
                    claims = golden[url]["golden_comments"]
                    groups.setdefault(url, {})[tool] = []
                    if not claims:
                        evaluations.setdefault(url, {})[tool] = {
                            "skipped": True,
                            "reason": "No golden comments",
                        }
                        continue
                    hits = (
                        self.hits.get(tool, self.hits.get("*", (0, 1)))
                        if entries
                        else ()
                    )
                    tp, fn = [], []
                    for i, claim in enumerate(claims):
                        row = dict(golden_comment=claim["comment"])
                        if i in hits:
                            row["matched_candidate"] = entries[0]["text"]
                        (tp if i in hits else fn).append(row)
                    grouped = len(entries) >= 2 and not self.hits
                    cleared = {e["text"] for e in entries[: 1 + grouped]} if tp else ()
                    extras = [
                        {"candidate": text}
                        for text in dict.fromkeys(e["text"] for e in entries)
                        if text not in cleared
                    ]
                    evaluations.setdefault(url, {})[tool] = dict(
                        true_positives=tp,
                        false_negatives=fn,
                        tp=len(tp),
                        fn=len(fn),
                        fp=len(extras),
                        false_positives=extras,
                        errors=[],
                    )
                    groups.setdefault(url, {})[tool] = [[0, 1]] if grouped else []
            for name, value in (
                ("evaluations.json", evaluations),
                ("dedup_groups.json", groups),
            ):
                score._write_json(model_dir / name, value)

    epoch = load_epoch(root=DEFAULT_ROOT)
    gate = read_json(DEFAULT_ROOT / "subsets.json")["gate"]
    url = next(u for u in gate if sum(b.pr_url == u for b in epoch.bugs) >= 3)
    run = tmp_path / "run"
    (run / "state").mkdir(parents=True)
    score._write_json(run / "state/a.json", dict(url=url, status="ok"))
    pr = run / score.io.pr_dir_name({"url": url})
    pr.mkdir()
    payload = pr / "post-review-payload.json"
    texts = ("matched candidate", "dedup sibling", "extra candidate")
    comments = [dict(body=t, path="a.py", line=i) for i, t in enumerate(texts, 1)]
    score._write_json(payload, dict(platform="github", payload={"comments": comments}))
    (pr / "diff.patch").write_text(
        "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1 +1,3 @@\n+one\n+two\n+three\n",
        encoding="utf-8",
    )
    score._write_json(run / "run.json", dict(run_id="run", urls=[url]))
    return ScoreCase(run, tmp_path / "ledger.jsonl", url, payload, [], {})


@pytest.fixture
def scored_run(score_case, tmp_path):
    """Score a run whose every PR has three comments, the first matching bugs ``hits``."""

    from dataclasses import replace

    from bench.runner import score

    def build(run_id, urls, hits, **manifest):
        run = tmp_path / "runs" / run_id
        (run / "state").mkdir(parents=True)
        for index, url in enumerate(urls):
            score._write_json(run / f"state/{index}.json", {"url": url, "status": "ok"})
            pr = run / score.io.pr_dir_name({"url": url})
            pr.mkdir()
            for name in ("post-review-payload.json", "diff.patch"):
                (pr / name).write_bytes((score_case.payload.parent / name).read_bytes())
        score._write_json(
            run / "run.json", {"run_id": run_id, "urls": list(urls), **manifest}
        )
        for judge, matched in hits.items():
            replace(
                score_case, run=run, hits={"*": matched}, ledger=tmp_path / "ledger"
            ).execute(judge=judge, epoch_id=manifest.get("epoch_id"))

    return build


@pytest.fixture
def pop_case(tmp_path):
    from pathlib import Path

    from bench.runner import populations
    from bench.runner.epochs import load_epoch

    epoch = load_epoch()
    contamination = populations.import_dispositions(
        Path(__file__).parent / "fixtures/leak-manifest-v2.json", epoch
    )
    contamination.update(
        status="frozen",
        agent_read_sha256="baseline",
        baseline_treatment_sha="baseline",
        leak_report_sha256="synthetic-report-digest",
        frozen_at="2026-10-19T00:00:00Z",
    )
    return epoch, contamination


def write(path, value):
    from bench.runner.epochs import canonical

    path.write_bytes(canonical(value))


def refuses(call, *args, match=None, **kwargs):
    with pytest.raises(ValueError, match=match):
        call(*args, **kwargs)
