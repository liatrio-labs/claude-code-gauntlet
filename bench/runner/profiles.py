"""Profile arithmetic over complete, Boolean per-golden observations."""

import re
from collections import Counter
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

from bench.runner.epochs import PROFILE_CATEGORIES, Profile, in_profile

SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
# A label, and not an index such as ``bounds[high]`` in quoted code.
_SEVERITY_RE = re.compile(rf"(?<!\w)\[({'|'.join(SEVERITIES)})\]", re.IGNORECASE)
# The comment counts results are reported at, to compare reviewers that post different
# amounts as if each had been held to the same length.
COMMENT_LIMITS = (4, 5, 8)


@dataclass(frozen=True, slots=True)
class ProfileMetrics:
    profile: Profile
    tp: int
    fp: int
    fn: int
    denominator: int
    recall: float | None
    precision_strict: float
    f1_strict: float
    f2_strict: float
    status: Literal["scored", "empty"]


def profile_metrics(
    observations: Sequence["BugObservation"], fp: int, profile: Profile
) -> ProfileMetrics:
    if profile not in PROFILE_CATEGORIES or type(fp) is not int or fp < 0:
        raise ValueError("invalid profile or false-positive count")
    selected = [o for o in observations if in_profile(o.category, profile)]
    if any(o.outcome == "unavailable" or o.errors for o in selected):
        raise ValueError("incomplete/error observations cannot produce metrics")
    tp = sum(o.outcome == "matched" for o in selected)
    fn = len(selected) - tp
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / len(selected) if selected else None
    return ProfileMetrics(
        profile,
        tp,
        fp,
        fn,
        len(selected),
        recall,
        precision,
        2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0,
        5 * tp / (5 * tp + fp + 4 * fn) if 5 * tp + fp + 4 * fn else 0.0,
        "scored" if selected else "empty",
    )


def severity_of(text: str | None) -> str:
    """The severity label a comment carries in its own text."""
    match = _SEVERITY_RE.search(text or "")
    return match[1].upper() if match else "UNKNOWN"


def first_comments(candidates: Sequence["Candidate"], limit: int) -> set[str]:
    """The ids of a reviewer's first ``limit`` comments on each pull request.

    Its most severe comments come first, by its own labels, and the order it posted them
    in breaks ties. A reviewer that uses no labels keeps its posted order.
    """
    ranks = (*SEVERITIES, "UNKNOWN")
    seen: Counter[str] = Counter()
    first = set()
    for c in sorted(
        candidates, key=lambda c: (ranks.index(severity_of(c.text)), c.index)
    ):
        seen[c.pr_url] += 1
        if seen[c.pr_url] <= limit:
            first.add(c.candidate_id)
    return first


def bugs_found(
    observations: Sequence["BugObservation"],
    profile: Profile,
    within: Collection[str] | None = None,
) -> tuple[int, int]:
    """Known bugs matched, by any comment or only by those in ``within``, and their total."""
    selected = [o for o in observations if in_profile(o.category, profile)]
    found = sum(
        any(within is None or m.candidate_id in within for m in o.matches)
        for o in selected
    )
    return found, len(selected)


if TYPE_CHECKING:
    from bench.runner.observations import BugObservation, Candidate
