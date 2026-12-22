"""Grade one review comment for correctness by reading the code it is about.

The judge asks whether a comment matches a known bug, and the adjudicator whether an
unmatched one is grounded in the lines it points at. Neither says whether it is true. This
grader reads the reviewed repository to decide that, and is never told which bugs are known.
"""

from __future__ import annotations

import json
import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from itertools import islice
from pathlib import Path
from threading import Timer
from typing import Literal, TypedDict, get_args

from bench.adjudicator.adjudicate import _extract_content, _transport
from bench.runner.epochs import confined, digest
from bench.runner.judges import Route
from bench.runner.scoring_costs import Usage, total_cost, usage_record

PROMPT = (Path(__file__).resolve().parent / "prompt.txt").read_text(encoding="utf-8")
MAX_REPLIES = 12
MAX_LINES = 400
MAX_MATCHES = 80
MAX_CHARS = 40_000
TOOL_TIMEOUT_S = 120
# Each later reply pays for these answers again.
MAX_REQUESTS = 8

Grade = Literal[
    "correct_valuable", "correct_minor", "partly_correct", "incorrect", "unverifiable"
]
GRADES: tuple[Grade, ...] = get_args(Grade)
_WORTH: dict[str, Grade] = {"valuable": "correct_valuable", "minor": "correct_minor"}
_CLAIMS: dict[str, Grade | None] = {
    "holds": None,
    "partly": "partly_correct",
    "fails": "incorrect",
    "cannot_tell": "unverifiable",
}


class Verdict(TypedDict):
    grade: Grade
    reason: str
    replies: int
    usage: list[Usage]
    cost_usd: float | None


@dataclass(frozen=True, slots=True)
class Comment:
    text: str
    path: str | None
    # Where in ``path`` the comment points, as the reviewer gave it.
    place: str
    pr_title: str


@dataclass(frozen=True, slots=True)
class Change:
    """A checkout of the reviewed code, and the commit and diff that led to it."""

    tree: Path
    base: str
    diff: str

    def _git(self, *args: str) -> str:
        done = subprocess.run(
            ["git", *args],
            cwd=self.tree,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TOOL_TIMEOUT_S,
        )
        if done.returncode:
            raise ValueError(done.stderr.strip()[:300])
        return done.stdout

    def files(self) -> dict[str, str]:
        """The diff of each changed file, by the path it has after the change."""
        parts = re.split(r"^(?=diff --git )", self.diff, flags=re.MULTILINE)
        found = {}
        for part in parts:
            header = re.match(r"diff --git .*? b/(.+)", part)
            if header:
                found[header[1].strip().strip('"')] = part
        return found

    def read_file(
        self, path: str, start: int = 1, end: int | None = None, version: str = "after"
    ) -> str:
        if version == "before":
            text = self._git("show", f"{self.base}:{path}")
        else:
            text = confined(self.tree, path).read_text(
                encoding="utf-8", errors="replace"
            )
        lines = text.splitlines()
        start = max(1, int(start))
        end = min(len(lines), int(end or start + MAX_LINES), start + MAX_LINES - 1)
        body = "\n".join(f"{n}: {lines[n - 1]}" for n in range(start, end + 1))
        return f"{path} lines {start}-{end} of {len(lines)}\n{body}"

    def search(self, pattern: str, path: str | None = None) -> str:
        where = ["--", path] if path else []
        # Read only what is shown: a loose pattern can match most of a large repository.
        with subprocess.Popen(
            ["git", "grep", "-n", "-I", "-E", "-e", pattern, *where],
            cwd=self.tree,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        ) as grep:
            timer = Timer(TOOL_TIMEOUT_S, grep.kill)
            timer.start()
            try:
                found = list(islice(grep.stdout or (), MAX_MATCHES + 1))
                if len(found) > MAX_MATCHES:
                    grep.kill()
                grep.wait()
            finally:
                timer.cancel()
        shown = [line.rstrip("\n")[:300] for line in found[:MAX_MATCHES]]
        if len(found) > MAX_MATCHES:
            shown.append("(more matches not shown)")
        # An exit status of 1 means that nothing matched.
        elif grep.returncode not in (0, 1):
            raise ValueError("\n".join(shown) or "the search was stopped")
        return "\n".join(shown) or "no matches"

    def show_diff(self, path: str) -> str:
        return self.files().get(path, "this file is not in the change")

    def answer(self, request: object) -> str:
        """Answer one request; a bad one is reported to the grader, which can try again."""
        tools: dict[str, Callable[..., str]] = {
            "read_file": self.read_file,
            "search": self.search,
            "diff": self.show_diff,
        }
        try:
            arguments = dict(request)  # type: ignore[call-overload]
            text = tools[arguments.pop("tool")](**arguments)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            text = f"error: {type(exc).__name__}: {exc}"
        except subprocess.TimeoutExpired:
            text = "error: timed out"
        return text[:MAX_CHARS]


def _opening(comment: Comment, change: Change) -> str:
    files = change.files()
    where = f"{comment.path} {comment.place}" if comment.path else "no file given"
    own = files.get(comment.path or "", "(the comment is not on a changed file)")
    return (
        f"Pull request: {comment.pr_title}\n\n"
        f"<comment on={json.dumps(where)}>\n{comment.text}\n</comment>\n\n"
        "Changed files:\n" + "\n".join(files) + "\n\n"
        f"<diff>\n{own[:MAX_CHARS]}\n</diff>"
    )


def _parse(content: str) -> dict:
    text = content.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*\n(.*)\n```", text, re.DOTALL)
    value = json.loads(fenced[1] if fenced else text)
    if not isinstance(value, dict):
        raise ValueError("reply is not a JSON object")
    return value


def _verdict(reply: dict) -> tuple[Grade, str]:
    grade = _CLAIMS[reply["claim"]] or _WORTH[reply["worth"]]
    return grade, str(reply.get("reason", ""))


def grader_id(pin: str) -> str:
    """Names everything that can change a grade, so two graders are never mixed."""
    source = Path(__file__).read_text(encoding="utf-8")
    return digest([pin, PROMPT, source])[:16]


def grade_comment(
    comment: Comment,
    change: Change,
    pin: str,
    route: Route,
    transport: Callable[[str, dict, dict], dict] = _transport,
) -> Verdict:
    """Ask the grader until it decides, answering what it wants to read."""
    headers = {
        "Authorization": f"Bearer {route.api_key}",
        "Content-Type": "application/json",
    }
    messages = [
        {"role": "system", "content": PROMPT},
        {"role": "user", "content": _opening(comment, change)},
    ]
    usage: list[Usage] = []
    for count in range(1, MAX_REPLIES + 1):
        payload = {"model": pin, "messages": messages, **route.overrides}
        reply = transport(route.base_url + "chat/completions", headers, payload)
        usage.append(usage_record(reply, pin))
        content = _extract_content(reply)
        try:
            value = _parse(content)
            if "requests" in value:
                following = "\n\n".join(
                    f"<result request={json.dumps(json.dumps(r))}>\n"
                    f"{change.answer(r)}\n</result>"
                    for r in value["requests"][:MAX_REQUESTS]
                )
            else:
                grade, reason = _verdict(value)
                return Verdict(
                    grade=grade,
                    reason=reason,
                    replies=count,
                    usage=usage,
                    cost_usd=total_cost(usage),
                )
        except (ValueError, KeyError, TypeError) as exc:
            following = f"That reply does not have the required form: {exc!r}"
        if count == MAX_REPLIES - 1:
            following += "\n\nThis is your last reply. Give the claim and worth now."
        messages += [
            {"role": "assistant", "content": content},
            {"role": "user", "content": following},
        ]
    raise ValueError(f"no grade within {MAX_REPLIES} replies")
