"""The models that may score a review: how each is reached, by which key, at what price."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

_SNAPSHOT_DATE = re.compile(r"-\d{4}-?\d{2}-?\d{2}$")

# One Vercel AI Gateway key reaches every judge, at the providers' own prices.
GATEWAY_KEY = "AI_GATEWAY_API_KEY"
GATEWAY_URL = "https://ai-gateway.vercel.sh/v1/"


@dataclass(frozen=True, slots=True)
class Judge:
    base_url: str
    key_names: tuple[str, ...]
    # USD per million tokens: input, output, cache read, cache write.
    prices: tuple[float, float, float, float]
    # The gateway's name for the model, which starts with the provider that makes it.
    gateway_model: str
    # The provider's default. The gateway does not promise to keep it, so it is told.
    effort: str


@dataclass(frozen=True, slots=True)
class Route:
    """One judge's address and key, and what a request must say differently there."""

    base_url: str
    api_key: str = field(repr=False)
    overrides: Mapping[str, object] = field(default_factory=dict)


JUDGES = {
    "gpt-6.2-sol": Judge(
        "https://api.openai.com/v1/",
        ("OPENAI_API_KEY",),
        (2.0, 10.0, 0.1, 2.5),
        "openai/gpt-6.2-sol",
        "medium",
    ),
    "claude-opus-5-5": Judge(
        "https://api.anthropic.com/v1/",
        ("BENCH_JUDGE_API_KEY", "ANTHROPIC_API_KEY"),
        (4.0, 20.0, 0.2, 5.0),
        "anthropic/claude-opus-5.5",
        "medium",
    ),
}


def judge_for(pin: str) -> Judge:
    """Refuse an unlisted model before anything is sent or spent."""
    if pin not in JUDGES:
        raise ValueError(f"no judge entry for model {pin!r}")
    return JUDGES[pin]


def key_names(pin: str) -> tuple[str, ...]:
    """Every key that can reach ``pin``, the one that is used first in front."""
    return (GATEWAY_KEY, *judge_for(pin).key_names)


def route_for(pin: str, find_key: Callable[[str], str | None]) -> Route | None:
    """The route of the first key ``find_key`` knows, or None without one."""
    judge = judge_for(pin)
    for name in key_names(pin):
        if not (key := find_key(name)):
            continue
        if name != GATEWAY_KEY:
            return Route(judge.base_url, key)
        # Other hosts serve these models too, so only the maker may answer.
        maker = judge.gateway_model.split("/")[0]
        return Route(
            GATEWAY_URL,
            key,
            {
                "model": judge.gateway_model,
                "reasoning_effort": judge.effort,
                "providerOptions": {"gateway": {"only": [maker]}},
            },
        )
    return None


def prices_for(model: str | None) -> tuple[float, float, float, float] | None:
    """Price a reply, which may name the pin, its dated snapshot or its gateway name."""
    model = model or ""
    for pin, judge in JUDGES.items():
        if model == judge.gateway_model or pin in (
            model,
            _SNAPSHOT_DATE.sub("", model),
        ):
            return judge.prices
    return None
