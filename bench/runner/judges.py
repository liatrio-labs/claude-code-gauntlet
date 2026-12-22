"""The models that may score a review: where each is called, by which key, at what price."""

from __future__ import annotations

import re
from dataclasses import dataclass

_SNAPSHOT_DATE = re.compile(r"-\d{4}-?\d{2}-?\d{2}$")


@dataclass(frozen=True, slots=True)
class Judge:
    base_url: str
    key_names: tuple[str, ...]
    # USD per million tokens: input, output, cache read, cache write.
    prices: tuple[float, float, float, float]


JUDGES = {
    "gpt-6.2-sol": Judge(
        "https://api.openai.com/v1/", ("OPENAI_API_KEY",), (2.0, 10.0, 0.1, 2.5)
    ),
    "claude-opus-5-5": Judge(
        "https://api.anthropic.com/v1/",
        ("BENCH_JUDGE_API_KEY", "ANTHROPIC_API_KEY"),
        (4.0, 20.0, 0.2, 5.0),
    ),
}


def judge_for(pin: str) -> Judge:
    """Refuse an unlisted model before anything is sent or spent."""
    if pin not in JUDGES:
        raise ValueError(f"no judge entry for model {pin!r}")
    return JUDGES[pin]


def prices_for(model: str | None) -> tuple[float, float, float, float] | None:
    """Price a reply; providers may answer an undated pin with its dated snapshot."""
    judge = JUDGES.get(model or "") or JUDGES.get(_SNAPSHOT_DATE.sub("", model or ""))
    return judge.prices if judge else None
