"""Where grades live, and how they are read back.

Each grade is one file, written as it arrives, so a stopped run loses none it has paid
for. The grades of a stored score sit beside its packet and never inside it, so the
packet's own receipt keeps holding.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict

from bench.grader.grade import GRADES, Grade, Verdict, grader_id
from bench.runner.epochs import digest, read_json
from bench.runner.observations import ScorePacket
from bench.runner.validity import atomic_json


class StoredGrade(TypedDict):
    comment: str
    grader: str
    verdict: Verdict


@dataclass(frozen=True, slots=True)
class Grades:
    """One grader's grades of one group of comments, by a name unique in the group."""

    directory: Path
    pin: str

    @classmethod
    def under(cls, parent: Path, pin: str) -> Grades:
        # Grades from a changed prompt or grader never answer for this one.
        return cls(parent / f"{pin}-{grader_id(pin)}", pin)

    def _path(self, comment: str) -> Path:
        return self.directory / f"{digest(comment)[:24]}.json"

    def save(self, comment: str, verdict: Verdict) -> None:
        value = StoredGrade(comment=comment, grader=self.pin, verdict=verdict)
        atomic_json(self._path(comment), value)

    def get(self, comment: str) -> Verdict | None:
        path = self._path(comment)
        if not path.is_file():
            return None
        stored: StoredGrade = read_json(path)
        if stored["comment"] != comment:
            raise ValueError("a stored grade belongs to another comment")
        return stored["verdict"]


def of_packet(packet: ScorePacket, pin: str) -> Grades:
    run_dir: Path = packet.root.parents[2]
    return Grades.under(run_dir / "grades" / f"{packet.score_ref.score_id}", pin)


def grade_counts(packet: ScorePacket, pin: str) -> dict[Grade, int] | None:
    """Comments per grade, or None unless this grader has graded every comment."""
    grades = of_packet(packet, pin)
    verdicts = [grades.get(c.candidate_id) for c in packet.candidates]
    counts = Counter(v["grade"] for v in verdicts if v)
    return None if None in verdicts else {grade: counts[grade] for grade in GRADES}
