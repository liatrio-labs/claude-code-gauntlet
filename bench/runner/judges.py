"""The models that may score a review: how each is reached, by which key, at what price."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import TypedDict

_SNAPSHOT_DATE = re.compile(r"-\d{4}-?\d{2}-?\d{2}$")

# One Vercel AI Gateway key reaches every judge.
GATEWAY_KEY = "AI_GATEWAY_API_KEY"
GATEWAY_URL = "https://ai-gateway.vercel.sh/v1/"
# The one judge key that a review also runs on.
REVIEWER_KEY = "ANTHROPIC_API_KEY"


class Prices(TypedDict):
    """USD per million tokens, under the names a usage record gives the counts."""

    input_tokens: float
    output_tokens: float
    cache_read_input_tokens: float
    cache_creation_input_tokens: float


@dataclass(frozen=True, slots=True)
class Judge:
    base_url: str
    key_names: tuple[str, ...]
    prices: Prices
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

    @property
    def completions_url(self) -> str:
        return self.base_url.rstrip("/") + "/chat/completions"


JUDGES = {
    "gpt-6.2-sol": Judge(
        base_url="https://api.openai.com/v1/",
        key_names=("OPENAI_API_KEY",),
        prices=Prices(
            input_tokens=2.0,
            output_tokens=10.0,
            cache_read_input_tokens=0.1,
            cache_creation_input_tokens=2.5,
        ),
        gateway_model="openai/gpt-6.2-sol",
        effort="medium",
    ),
    "claude-opus-5-5": Judge(
        base_url="https://api.anthropic.com/v1/",
        key_names=("BENCH_JUDGE_API_KEY", REVIEWER_KEY),
        prices=Prices(
            input_tokens=4.0,
            output_tokens=20.0,
            cache_read_input_tokens=0.2,
            cache_creation_input_tokens=5.0,
        ),
        gateway_model="anthropic/claude-opus-5.5",
        effort="medium",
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


def scoring_only_keys() -> set[str]:
    """Every judge key that a review has no use for, so must never be handed."""
    names = {name for judge in JUDGES.values() for name in judge.key_names}
    return (names | {GATEWAY_KEY}) - {REVIEWER_KEY}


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


def prices_for(model: str | None) -> Prices | None:
    """Price a reply, which may name the pin, its dated snapshot or its gateway name."""
    model = model or ""
    for pin, judge in JUDGES.items():
        if model == judge.gateway_model or pin in (
            model,
            _SNAPSHOT_DATE.sub("", model),
        ):
            return judge.prices
    return None
