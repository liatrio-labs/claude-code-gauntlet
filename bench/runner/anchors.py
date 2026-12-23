"""Reviewers the benchmark compares the plugin against, run on the same pull requests.

``naive`` is one bare prompt over the diff. ``code-review`` is Claude Code's built-in
review. Each runs in the plugin's isolated environment without the plugin, and leaves the
payload the plugin's dry run leaves, so one adapter and one judge score all of them.
"""

from __future__ import annotations

import glob
import json
import os
import re
import shutil
import subprocess
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

from bench.runner import invoke, ledger
from bench.runner.contracts import ANCHORS, NAIVE_MAX_TURNS
from bench.runner.costs import parse_costs

# The bare review has no plugin to capture comments, so it reports them in a block that
# extract_comments reads back.
_NAIVE_OUTPUT_CONTRACT = (
    "\n\nOutput contract: after your review, END your final message with a single "
    "fenced code block tagged `json` and nothing after it. The block must contain "
    "exactly this shape:\n"
    "```json\n"
    '{"comments": [{"path": "<file path>", "line": <integer line number>, '
    '"body": "<the full review comment>"}]}\n'
    "```\n"
    "Emit one object per distinct issue, in the diff's order; use an empty list "
    '("comments": []) if you found no issues. Each body must be self-contained and '
    "stand on its own without referring to your other comments."
)
# An opening fence at the start of a line. Backticks inside a JSON string never match,
# because json.dumps keeps the object on one physical line.
_FENCE_OPEN_RE = re.compile(r"^```[^\n]*\n", re.MULTILINE)
_JSON_BLOCK_RE = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)
_TRAILING_FENCE_RE = re.compile(r"\s*```\s*$")

_ANSWER_TOOL = "StructuredOutput"
# The fields the built-in review reports for each finding.
_FINDINGS_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["findings"],
    "properties": {
        "findings": {
            "type": "array",
            "description": "Every finding of the review, in the order it ranked them.",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["file", "line", "summary", "failure_scenario"],
                "properties": {
                    "file": {"type": "string"},
                    "line": {"type": ["integer", "null"]},
                    "summary": {"type": "string"},
                    "failure_scenario": {"type": "string"},
                },
            },
        }
    },
}


@dataclass(frozen=True, slots=True)
class Job:
    pr: dict
    diff: str
    title: str | None
    effort: str | None


def _naive_arguments(job: Job) -> tuple[list[str], str]:
    title = job.title or "PR #{}".format(job.pr["pr_number"])
    return (
        ["--max-turns", str(NAIVE_MAX_TURNS)],
        f"You are reviewing a pull request titled: {title}\n\n"
        "Below is the full diff of the change. Review it and report any bugs, "
        "correctness problems, security issues, or notable quality concerns as concise "
        "review comments, each citing the file and line it refers to. Only report real, "
        "grounded issues.\n\n"
        "----- BEGIN DIFF -----\n"
        f"{job.diff}\n----- END DIFF -----\n{_NAIVE_OUTPUT_CONTRACT}",
    )


def _valid_comment(item: object) -> bool:
    """The adapter needs a ``body`` and accepts an optional ``path`` and ``line``."""
    if not isinstance(item, dict):
        return False
    body, path, line = item.get("body"), item.get("path"), item.get("line")
    return (
        isinstance(body, str)
        and bool(body.strip())
        and (path is None or isinstance(path, str))
        and (line is None or (isinstance(line, int) and not isinstance(line, bool)))
    )


def _parse_comments_block(body: str) -> list[dict] | None:
    try:
        obj = json.loads(body.strip())
    except ValueError:
        return None
    block = obj.get("comments") if isinstance(obj, dict) else None
    if not isinstance(block, list) or not all(map(_valid_comment, block)):
        return None
    return block


def extract_comments(result_text: str | None) -> list[dict] | None:
    """Return the comments in the review's final fenced block, or None.

    The last opening fence runs to the end of the text, so a comment that itself contains
    a fence cannot cut the block short. When that block is malformed, the last earlier
    block that parses wins, which lets a model echo the prompt's example first.
    """
    text = result_text or ""
    for match in reversed(list(_FENCE_OPEN_RE.finditer(text))):
        tail = _TRAILING_FENCE_RE.sub("", text[match.end() :])
        if not tail.strip():
            continue  # This was the closing fence.
        block = _parse_comments_block(tail)
        if block is not None:
            return block
        break
    comments = None
    for body in _JSON_BLOCK_RE.findall(text):
        block = _parse_comments_block(body)
        if block is not None:
            comments = block
    return comments


def _code_review_arguments(job: Job) -> tuple[list[str], str]:
    # A commit range reviews the pinned change. A pull request number would review
    # whatever the author has pushed since.
    target = "{base_sha}...{head_sha}".format(**job.pr)
    return (
        ["--json-schema", json.dumps(_FINDINGS_SCHEMA)],
        f"/code-review {job.effort} {target}",
    )


def _subagent_answers(session: str, config: Path) -> Iterator[object]:
    """What the session's subagents passed to the structured-output tool, latest first."""
    pattern = f"projects/*/{glob.escape(session)}/subagents/**/*.jsonl"
    # The review can start helpers of its own, which finish before it does.
    for path in sorted(
        config.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True
    ):
        for line in reversed(path.read_text(encoding="utf-8").splitlines()):
            try:
                content = json.loads(line)["message"]["content"]
                calls = [b["input"] for b in content if b.get("name") == _ANSWER_TOOL]
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            yield from reversed(calls)


def _code_review_comments(envelope: dict, config: Path) -> list[dict] | None:
    # The review runs in a subagent. Claude Code gives the answer to that subagent's caller
    # and leaves it out of the envelope, so the subagent's transcript is where it is.
    answers = [envelope.get("structured_output")]
    if session := envelope.get("session_id"):
        answers += _subagent_answers(session, config)
    return next(
        (c for a in answers if (c := _findings_as_comments(a)) is not None), None
    )


def _findings_as_comments(output: object) -> list[dict] | None:
    findings = output.get("findings") if isinstance(output, dict) else None
    if not isinstance(findings, list):
        return None
    try:
        comments = [
            {
                "path": f["file"],
                "line": f["line"],
                "body": f"{f['summary']}\n\n{f['failure_scenario']}".strip(),
            }
            for f in findings
        ]
    except (KeyError, TypeError):
        return None
    return comments if all(map(_valid_comment, comments)) else None


# For each anchor: the arguments after ``claude -p`` with the text for standard input, and
# the comments of a finished run, from its result envelope and the Claude configuration
# directory it ran with. None means that it left no usable answer.
_STEPS: dict[
    str,
    tuple[
        Callable[[Job], tuple[list[str], str]],
        Callable[[dict, Path], list[dict] | None],
    ],
] = {
    "naive": (
        _naive_arguments,
        lambda envelope, _: extract_comments(envelope.get("result")),
    ),
    "code-review": (_code_review_arguments, _code_review_comments),
}


def _write_payload(comments: list[dict], pr_dir: Path) -> Path:
    dest = pr_dir / "post-review-payload.json"
    dest.write_text(
        json.dumps(
            {
                "platform": "github",
                "endpoint": None,
                "method": None,
                "payload": {"event": "COMMENT", "comments": comments},
                "skipped": [],
            }
        ),
        encoding="utf-8",
    )
    return dest


def invoke_anchor(
    name,
    worktree,
    pr,
    run_dir,
    diff_text,
    bench_entry,
    timeout_s,
    child_auth=ledger.API_AUTH_MODE,
    child_effort=None,
):
    """Run one anchor review and return an :class:`invoke.InvokeResult`."""
    anchor = ANCHORS[name]
    build_arguments, read_comments = _STEPS[name]
    run_dir = Path(run_dir)
    env = invoke.build_env(pr, run_dir, os.environ, child_auth=child_auth)
    pr_dir = run_dir / invoke.pr_dir_name(pr)
    pr_dir.mkdir(parents=True, exist_ok=True)
    raw_path = pr_dir / anchor.raw_name

    def result(status, **kwargs):
        return invoke.InvokeResult(status, raw_json_path=str(raw_path), **kwargs)

    claude_bin = invoke.pinned_cli(run_dir) or shutil.which(
        "claude", path=env.get("PATH") or os.environ.get("PATH")
    )
    if not claude_bin:
        return result("failed", reason="claude_not_found")

    arguments, prompt = build_arguments(
        Job(pr, diff_text or "", (bench_entry or {}).get("pr_title"), child_effort)
    )
    cmd = [
        claude_bin,
        "-p",
        "--output-format",
        "json",
        "--dangerously-skip-permissions",
        *arguments,
    ]
    manifest_path = run_dir / "run.json"
    manifest = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.is_file()
        else {}
    )
    model = (manifest.get("requested_models") or {}).get(
        "orchestrator"
    ) or manifest.get("child_model")
    if model not in (None, "inherit"):
        cmd += ["--model", model]
    if child_effort is not None:
        cmd += ["--effort", child_effort]
    invoke.own_objects(env, worktree, pr_dir / "objects")
    cmd = invoke.confine(
        cmd,
        env,
        plugin=invoke.REPO_ROOT,
        work=[worktree, pr_dir, Path(run_dir) / "output"],
        mirrors=invoke._mirrors_dir(run_dir),
    )

    proc = subprocess.Popen(
        cmd,
        cwd=str(Path(worktree).resolve()),
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
        text=True,
        encoding="utf-8",
    )
    try:
        out, _ = proc.communicate(input=prompt, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        invoke._kill_group(proc)
        try:
            out, _ = proc.communicate(timeout=10)
        except (subprocess.TimeoutExpired, ValueError, OSError):
            out = ""
        invoke.settle(proc, pr_dir, run_dir / "output", keep=[worktree])
        raw_path.write_text(out or "", encoding="utf-8")
        return result("timeout", reason="watchdog_timeout")

    invoke.settle(proc, pr_dir, run_dir / "output", keep=[worktree])
    raw_path.write_text(out or "", encoding="utf-8")
    envelope = invoke.parse_result_envelope(out)
    if invoke._has_askuserquestion(out, envelope):
        return result("invalid", reason="askuserquestion_detected")
    costs = parse_costs(envelope or {})
    spent = {"cost_usd": costs["cost_usd"], "per_model": costs["per_model"]}
    if envelope is None or proc.returncode != 0 or envelope.get("is_error"):
        reason = invoke._fail_reason(proc.returncode, envelope)
        return result("failed", reason=reason, **spent)
    comments = read_comments(envelope, Path(env["CLAUDE_CONFIG_DIR"]))
    if comments is None:
        return result("failed", reason=anchor.unparseable, **spent)
    return result("ok", payload_path=str(_write_payload(comments, pr_dir)), **spent)
