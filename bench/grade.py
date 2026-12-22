#!/usr/bin/env python3
"""Grade review comments for correctness, or check the grader against labelled comments.

    bench/grade.py run PACKET... --max-usd N
    bench/grade.py check TEST_JSONL --sample N --max-usd N

``run`` grades every comment of a stored score and keeps each grade as it arrives, so a
stopped run continues where it left off. ``check`` grades comments people have already
labelled right or wrong and reports how often the grader agrees. Both call a paid model
and send nothing more once the replies have cost --max-usd.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from threading import Lock

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from bench.adjudicator.adjudicate import _transport  # noqa: E402
from bench.grader import store  # noqa: E402
from bench.grader.grade import (  # noqa: E402
    GRADES,
    Change,
    Comment,
    Grade,
    Verdict,
    grade_comment,
    grader_id,
)
from bench.runner import mirrors  # noqa: E402
from bench.runner.contracts import _load_dotenv_key  # noqa: E402
from bench.runner.epochs import from_context, load_epoch, read_json  # noqa: E402
from bench.runner.judges import JUDGES, Route, key_names, route_for  # noqa: E402
from bench.runner.observations import load_packet  # noqa: E402
from bench.runner.scoring_costs import total_cost, usage_record  # noqa: E402

WORKSPACE = REPO_ROOT / "bench" / "workspace"
WORKERS = 6

# https://huggingface.co/datasets/dcloud347/CRJudgeBenchmark. It carries no license, so
# its rows stay out of this repository and only the agreement numbers are kept.
LABELLED_REVISION = "66bd8ac78d566c10325b57e9c384755320fd63d8"
LABELLED_SHA256 = "d320ae1ca0e86c0cc98003f638b3c961154d115e50840cfb04787111298ce92d"
LABELLED_SEED = "grader-check-v1"


class OverBudget(Exception):
    pass


@dataclass(slots=True)
class Meter:
    """Sends requests until their replies have cost ``limit``."""

    limit: float
    send: Callable[[str, dict, dict], dict] = _transport
    spent: float = 0.0
    lock: Lock = field(default_factory=Lock)

    def __call__(self, url: str, headers: dict, payload: dict) -> dict:
        with self.lock:
            if self.spent >= self.limit:
                raise OverBudget
        reply = self.send(url, headers, payload)
        cost = total_cost([usage_record(reply, payload["model"])])
        with self.lock:
            # A reply with no price would let the run spend without counting it.
            self.spent = self.limit if cost is None else self.spent + cost
        return reply


@dataclass(frozen=True, slots=True)
class Job:
    """The comments on one change, with how to check that change out."""

    repo: str
    name: str
    checkout: Callable[[Path], tuple[Path, Change]]
    comments: tuple[tuple[Comment, Callable[[Verdict], None]], ...]


@contextmanager
def _checked_out(job: Job) -> Iterator[Change]:
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="grade-", dir=WORKSPACE) as root:
        tree = Path(root) / "tree"
        mirror, change = job.checkout(tree)
        try:
            yield change
        finally:
            mirrors.remove_worktree(mirror, tree)


def grade_jobs(jobs: Iterable[Job], pin: str, route: Route, meter: Meter) -> int:
    """Grade every comment and return how many could not be graded."""
    by_repo: dict[str, list[Job]] = defaultdict(list)
    for job in jobs:
        by_repo[job.repo].append(job)

    # One repository's changes share a mirror, so one worker takes them all in turn.
    def work(repo_jobs: list[Job]) -> int:
        failed = 0
        for job in repo_jobs:
            left = len(job.comments)
            try:
                with _checked_out(job) as change:
                    for comment, keep in job.comments:
                        try:
                            keep(grade_comment(comment, change, pin, route, meter))
                            left -= 1
                        except (ValueError, OSError) as exc:
                            print(f"{job.name}: {exc}", file=sys.stderr)
            except OverBudget:
                print(f"{job.name}: stopped at the spending limit", file=sys.stderr)
            except subprocess.CalledProcessError as exc:
                detail = (exc.stderr or b"")[:500]
                print(f"{job.name}: {exc}: {detail!r}", file=sys.stderr)
            except (ValueError, OSError, subprocess.SubprocessError) as exc:
                print(f"{job.name}: {exc}", file=sys.stderr)
            failed += left
        return failed

    with ThreadPoolExecutor(WORKERS) as pool:
        return sum(pool.map(work, by_repo.values()))


def _reviewed(meta: dict) -> Callable[[Path], tuple[Path, Change]]:
    def checkout(tree: Path) -> tuple[Path, Change]:
        mirror = mirrors.checkout(meta, WORKSPACE / "mirrors", tree)
        diff = subprocess.run(
            ["git", "diff", f"{meta['base_sha']}...{meta['head_sha']}"],
            cwd=tree,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        ).stdout
        return mirror, Change(tree, meta["base_sha"], diff)

    return checkout


def packet_jobs(path: Path, pin: str) -> Iterator[Job]:
    packet = load_packet(path)
    epoch = from_context(read_json(packet.root / "golden-context.json"))
    waiting = defaultdict(list)
    for candidate in store.ungraded(packet, pin):
        waiting[candidate.pr_url].append(candidate)
    for url, candidates in waiting.items():
        meta = dict(epoch.shas[url])
        title = epoch.scorer_input[url]["pr_title"]
        yield Job(
            f"{meta['owner']}/{meta['repo']}",
            url,
            _reviewed(meta),
            tuple(
                (
                    Comment(c.text, c.path, f"line {c.line}" if c.line else "", title),
                    partial(store.save, packet, pin, c),
                )
                for c in candidates
            ),
        )


def _with_file_headers(patch: str) -> str:
    """Add the headers git needs, which the labelled dataset leaves out of its patches."""
    parts = []
    for section in re.split(r"^(?=diff --git )", patch, flags=re.M):
        match = re.match(r"diff --git a/(.+) b/(.+)\n(?=@@ -(\S+) \+(\S+) @@)", section)
        if not match:
            continue
        old, new, before, after = match.groups()
        header = [match[0].rstrip("\n")]
        if before == "0,0":
            header += ["new file mode 100644", "--- /dev/null", f"+++ b/{new}"]
        elif after == "0,0":
            header += ["deleted file mode 100644", f"--- a/{old}", "+++ /dev/null"]
        else:
            if old != new:
                header += [f"rename from {old}", f"rename to {new}"]
            header += [f"--- a/{old}", f"+++ b/{new}"]
        body = section[match.end() :].rstrip("\n")
        parts.append("\n".join([*header, body, ""]))
    return "".join(parts)


def _patched(repo: str, base: str, patch: str) -> Callable[[Path], tuple[Path, Change]]:
    def checkout(tree: Path) -> tuple[Path, Change]:
        clone_url = f"https://github.com/{repo}.git"
        mirror = mirrors.ensure_pinned(clone_url, WORKSPACE / "mirrors", base)
        mirrors.make_worktree(mirror, base, base, base, tree, pr_number=None)
        subprocess.run(
            ["git", "apply", "--whitespace=nowarn", "-"],
            cwd=tree,
            input=_with_file_headers(patch).encode("utf-8"),
            capture_output=True,
            check=True,
        )
        return mirror, Change(tree, base, patch)

    return checkout


def labelled_jobs(
    rows: list[dict], sample: int, keep: Callable[[dict, Verdict], None]
) -> Iterator[Job]:
    """A random sample of the labelled comments, without the fields that give a label away."""

    def rank(row: dict) -> str:
        name = f"{LABELLED_SEED}:{row['instance_id']}:{row['judged_entry_id']}"
        return hashlib.sha256(name.encode()).hexdigest()

    grouped = defaultdict(list)
    for row in sorted(rows, key=rank)[:sample]:
        pull = row["pull_request"]
        change = row["repo"], pull["base_commit"], pull["patch_to_review"]
        grouped[change].append(row)
    for (repo, base, patch), members in grouped.items():
        comments = []
        for row in members:
            entry = next(
                e for e in row["code_review"] if e.get("id") == row["judged_entry_id"]
            )
            hunk = entry.get("diff_hunk")
            comments.append(
                (
                    Comment(
                        entry["body"],
                        entry.get("review_path"),
                        f"at the last line of this hunk:\n{hunk}" if hunk else "",
                        row["pull_request"]["title"],
                    ),
                    partial(keep, row),
                )
            )
        yield Job(repo, repo, _patched(repo, base, patch), tuple(comments))


def agreement(pairs: list[tuple[bool, Grade]]) -> dict[str, object]:
    """How often a grade says what the label says.

    Only a wholly correct comment counts as right. A comment the grader could not verify
    disagrees with either label, so the grader gains nothing by declining to decide.
    """
    correct = {"correct_valuable", "correct_minor"}
    agree = Counter(
        label
        for label, grade in pairs
        if grade != "unverifiable" and (grade in correct) == label
    )
    labels = Counter(label for label, _ in pairs)
    decided = [(lab, g in correct) for lab, g in pairs if g != "unverifiable"]
    n = len(decided)
    observed = sum(a == b for a, b in decided) / n if n else 0.0
    chance = sum(
        (sum(a == v for a, _ in decided) / n) * (sum(b == v for _, b in decided) / n)
        for v in (True, False)
        if n
    )
    return {
        "comments": len(pairs),
        "accuracy": sum(agree.values()) / len(pairs) if pairs else None,
        "right_comments_called_right": agree[True] / labels[True]
        if labels[True]
        else None,
        "wrong_comments_called_wrong": agree[False] / labels[False]
        if labels[False]
        else None,
        "kappa": (observed - chance) / (1 - chance) if chance < 1 else None,
        "unverifiable": len(pairs) - n,
        "table": {
            str(label).lower(): {g: sum(p == (label, g) for p in pairs) for g in GRADES}
            for label in (True, False)
        },
    }


def _check(path: Path, sample: int, pin: str, route: Route, meter: Meter) -> int:
    if hashlib.sha256(path.read_bytes()).hexdigest() != LABELLED_SHA256:
        raise ValueError(f"{path} is not test.jsonl of revision {LABELLED_REVISION}")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    graded: list[tuple[dict, Verdict]] = []
    jobs = labelled_jobs(rows, sample, lambda row, v: graded.append((row, v)))
    failed = grade_jobs(jobs, pin, route, meter)
    slices = {"all": graded}
    for source in sorted({row["source"] for row, _ in graded}):
        slices[source] = [(r, v) for r, v in graded if r["source"] == source]
    print(
        json.dumps(
            {
                "revision": LABELLED_REVISION,
                "grader": pin,
                "grader_id": grader_id(pin),
                "ungraded": failed,
                "spent_usd": round(meter.spent, 2),
                "agreement": {
                    name: agreement([(r["trustworthy"], v["grade"]) for r, v in part])
                    for name, part in slices.items()
                },
            },
            indent=2,
        )
    )
    return 1 if failed else 0


def _run(packets: list[Path], pin: str, route: Route, meter: Meter) -> int:
    jobs = [job for path in packets for job in packet_jobs(path, pin)]
    failed = grade_jobs(jobs, pin, route, meter)
    for path in packets:
        packet = load_packet(path)
        print(f"{packet.run_id}: {store.grade_counts(packet, pin) or 'incomplete'}")
    print(f"spent ${meter.spent:.2f}; {failed} comments not graded")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("packets", nargs="+", type=Path)
    check = commands.add_parser("check")
    check.add_argument("labelled", type=Path)
    check.add_argument("--sample", type=int, required=True)
    for command in (run, check):
        command.add_argument("--max-usd", type=float, required=True)
        command.add_argument(
            "--grader", choices=list(JUDGES), default=load_epoch().judge_pin
        )
    args = parser.parse_args(argv)

    route = route_for(
        args.grader,
        lambda name: (
            os.environ.get(name) or _load_dotenv_key(REPO_ROOT / "bench/.env", name)
        ),
    )
    if route is None:
        parser.error(f"grading needs one of: {', '.join(key_names(args.grader))}")
    meter = Meter(args.max_usd)
    if args.command == "run":
        return _run([p.resolve() for p in args.packets], args.grader, route, meter)
    return _check(args.labelled, args.sample, args.grader, route, meter)


if __name__ == "__main__":
    sys.exit(main())
