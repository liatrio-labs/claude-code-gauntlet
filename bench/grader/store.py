"""Where the grades of a stored score live, and how they are read back.

Grades sit beside the score packet they describe, never inside it, so a packet's own
receipt keeps holding and a score can be graded at any time after it was made.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import TypedDict

from bench.grader.grade import GRADES, Grade, Verdict, grader_id
from bench.runner.contracts import exclusive_json
from bench.runner.epochs import digest, read_json
from bench.runner.observations import Candidate, ScorePacket


class StoredGrade(TypedDict):
    candidate_id: str
    grader: str
    grader_id: str
    verdict: Verdict


def _directory(packet: ScorePacket, pin: str) -> Path:
    runs: Path = packet.root.parents[2]
    return runs / "grades" / f"{packet.score_ref.score_id}" / f"{pin}-{grader_id(pin)}"


def _path(packet: ScorePacket, pin: str, candidate: Candidate) -> Path:
    return _directory(packet, pin) / f"{digest(candidate.candidate_id)[:24]}.json"


def save(packet: ScorePacket, pin: str, candidate: Candidate, verdict: Verdict) -> None:
    value = StoredGrade(
        candidate_id=candidate.candidate_id,
        grader=pin,
        grader_id=grader_id(pin),
        verdict=verdict,
    )
    exclusive_json(_path(packet, pin, candidate), value)


def ungraded(packet: ScorePacket, pin: str) -> list[Candidate]:
    return [c for c in packet.candidates if not _path(packet, pin, c).is_file()]


def grade_counts(packet: ScorePacket, pin: str) -> dict[Grade, int] | None:
    """Comments per grade, or None unless this grader has graded every comment."""
    if ungraded(packet, pin):
        return None
    counts: Counter[Grade] = Counter()
    for candidate in packet.candidates:
        stored: StoredGrade = read_json(_path(packet, pin, candidate))
        if stored["candidate_id"] != candidate.candidate_id:
            raise ValueError("a stored grade belongs to another comment")
        counts[stored["verdict"]["grade"]] += 1
    return {grade: counts[grade] for grade in GRADES}
