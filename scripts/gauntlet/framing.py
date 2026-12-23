"""Keep reviewed content from impersonating prompt block boundaries."""

import re
import secrets
import sys
import unicodedata
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from typing import AnyStr, Literal, get_args

BlockTag = Literal["untrusted-code-content", "project-rules", "review-rules"]

# unicodedata has no Default_Ignorable_Code_Point, so its non-Cf members are listed.
_IGNORABLE_NON_CF = (
    0x034F,
    0x115F,
    0x1160,
    0x17B4,
    0x17B5,
    *range(0x180B, 0x180E),
    0x3164,
    *range(0xFE00, 0xFE10),
    0xFFA0,
    *range(0xE0100, 0xE01F0),
)
_FORMAT = "".join(
    re.escape(chr(c))
    for c in range(sys.maxunicode + 1)
    if unicodedata.category(chr(c)) == "Cf" or c in _IGNORABLE_NON_CF
)
_GAP = rf"[\s{_FORMAT}]*"
_NAME_GAP = rf"[{_FORMAT}]*"
_NAMES = "|".join(
    _NAME_GAP.join(re.escape(ch) for ch in tag) for tag in get_args(BlockTag)
)
# Models can read past gaps, and forged blocks can impersonate other trust levels.
# The second gap only follows a literal slash, which keeps matching linear in gap length.
_BOUNDARY = re.compile(
    rf"<{_GAP}(?:/(?P<after>{_GAP}))?(?P<name>{_NAMES})(?![\w.:-])", re.IGNORECASE
)


def _neutralize(match: re.Match[str]) -> str:
    if match["after"] is not None:
        return rf"<\/{match['after']}{match['name']}"
    return "<\\" + match[0][1:]


def _escape_attribute(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace('"', "&quot;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


_RECORDED_IDS: ContextVar[Iterator[str] | None] = ContextVar(
    "recorded_frame_ids", default=None
)


@contextmanager
def replay_frame_ids(ids: Sequence[str]) -> Iterator[None]:
    """Reuse a recorded run's frame ids, in the order it drew them.

    A frame id stops reviewed text from closing its own block, so a live review must
    never take its ids from here.
    """
    recorded = iter(ids)
    token = _RECORDED_IDS.set(recorded)
    try:
        yield
        if next(recorded, None) is not None:
            raise ValueError("the recorded run drew more frame ids than this one")
    finally:
        _RECORDED_IDS.reset(token)


def _frame_id() -> str:
    recorded = _RECORDED_IDS.get()
    if recorded is None:
        return secrets.token_hex(16)
    value = next(recorded, None)
    if value is None or re.fullmatch(r"[0-9a-f]{32}", value) is None:
        raise ValueError("the recorded frame ids ran out or are malformed")
    return value


def frame(
    tag: BlockTag, body: AnyStr, attrs: Mapping[str, str] | None = None
) -> AnyStr:
    nonce = _frame_id()
    pairs = {**(attrs or {}), "id": nonce}
    rendered = "".join(f' {k}="{_escape_attribute(v)}"' for k, v in pairs.items())
    opening = f"<{tag}{rendered}>\n"
    closing = f'</{tag} id="{nonce}">'
    if isinstance(body, bytes):
        text = body.decode("utf-8", "surrogateescape")
        framed = _BOUNDARY.sub(_neutralize, text).encode("utf-8", "surrogateescape")
        return opening.encode() + framed + closing.encode()
    return opening + _BOUNDARY.sub(_neutralize, body) + closing


@dataclass(frozen=True, slots=True)
class FrameSpan:
    offset: int
    limit: int


@dataclass(frozen=True, slots=True)
class FrameLayout:
    content: bytes
    opening: FrameSpan
    sections: tuple[FrameSpan, ...]
    closing: FrameSpan


def frame_sections(
    tag: BlockTag, sections: Sequence[bytes], attrs: Mapping[str, str] | None = None
) -> FrameLayout:
    """Frame once and locate complete LF-terminated records without parsing their text."""
    if any(not section.endswith(b"\n") for section in sections):
        raise ValueError("frame sections must end with LF")
    content = frame(tag, b"".join(sections), attrs)
    opening = FrameSpan(1, content[: content.index(b">\n") + 2].count(b"\n"))
    row = opening.offset + opening.limit
    spans = []
    for section in sections:
        span = FrameSpan(row, section.count(b"\n"))
        spans.append(span)
        row += span.limit
    return FrameLayout(content, opening, tuple(spans), FrameSpan(row, 1))
