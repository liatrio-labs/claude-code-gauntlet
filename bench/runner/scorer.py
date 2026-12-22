"""Private cwd-relative vendor execution through the provisioned environment."""

from __future__ import annotations

import copy
import os
import re
import subprocess
from pathlib import Path

from bench.runner.contracts import exclusive_json
from bench.runner.judges import judge_for
from bench.runner.scorer_source import materialize_scorer
from bench.runner.scoring_costs import recording_proxy

VENDOR_ENV = Path(__file__).resolve().parents[1] / "vendor/code-review-benchmark"
# The vendored dedup step exits 0 after giving up on a review and leaving its duplicates in.
_DEDUP_FALLBACKS = re.compile(r"^\s*Fallbacks\s*:\s*([1-9]\d*)", re.M)


def stage_inputs(epoch, candidates, pin, work_dir):
    results = Path(work_dir) / "results"
    model_dir = results / pin.strip().replace("/", "_")
    model_dir.mkdir(parents=True, exist_ok=False)
    exclusive_json(model_dir / "candidates.json", candidates)
    golden = copy.deepcopy(epoch.scorer_input)
    if set(candidates) - set(golden):
        raise ValueError("candidate URLs absent from named epoch")
    for url, entry in golden.items():
        entry["reviews"] = [
            {
                "tool": tool,
                "review_comments": [],
                "repo_name": entry["source_repo"],
                "pr_url": url,
            }
            for tool in candidates.get(url, {})
        ]
    exclusive_json(results / "benchmark_data.json", golden)
    return model_dir


def execute(
    epoch,
    pin,
    api_key,
    model_dir,
    *,
    tool=None,
    env=None,
    base_url=None,
    executor=subprocess.run,
):
    if not api_key:
        raise RuntimeError("no judge API key available to run the scorer")
    base_url = base_url or judge_for(pin).base_url
    model_dir = Path(model_dir).resolve()
    work_dir = model_dir.parent.parent
    run_env = dict(os.environ if env is None else env)
    with materialize_scorer(epoch.scorer_tree) as source:
        run_env.update(
            MARTIAN_MODEL=pin,
            MARTIAN_API_KEY=api_key,
            MARTIAN_BASE_URL=base_url,
            PYTHONPATH=str(source.resolve()),
        )
        logs = []
        for stage, module in (
            ("dedup", "step2_5_dedup_candidates"),
            ("judge", "step3_judge_comments"),
        ):
            command = [
                "uv",
                "run",
                "--project",
                str(VENDOR_ENV.resolve()),
                "--no-sync",
                "python",
                "-m",
                "code_review_benchmark." + module,
            ]
            if stage == "judge":
                command += ["--dedup-groups", str(model_dir / "dedup_groups.json")]
            if tool:
                command += ["--tool", tool]
            with recording_proxy(
                base_url, pin, model_dir / (stage + "-usage.json")
            ) as url:
                run_env["MARTIAN_BASE_URL"] = url
                result = executor(
                    command,
                    cwd=str(work_dir),
                    env=run_env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )
            log = work_dir / (stage + ".log")
            with log.open("x", encoding="utf-8") as stream:
                stream.write((result.stdout or "") + (result.stderr or ""))
            logs.append((stage, log))
            if result.returncode:
                tail = (result.stderr or result.stdout or "").strip()[-2000:]
                raise RuntimeError(
                    f"scorer stage {stage!r} failed (exit {result.returncode}): {tail}"
                )
            if stage == "dedup" and (
                fallbacks := _DEDUP_FALLBACKS.search(result.stdout or "")
            ):
                raise RuntimeError(
                    f"scorer dedup gave up on {fallbacks[1]} review(s); see {log}"
                )
        return tuple(logs)
