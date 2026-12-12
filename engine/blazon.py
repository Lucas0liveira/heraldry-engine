"""Parser for a small subset of blazon.

Grammar (case-insensitive, a final full stop is allowed):

    blazon   := tincture [ "," article ordinary tincture ]
    article  := "a" | "an"
    ordinary := "bend" | "fess" | "pale" | "chevron" | "cross" | "saltire" | "chief"
    tincture := "or" | "argent" | "azure" | "gules" | "vert" | "sable" | "purpure"

Examples: "Azure", "Azure, a bend Or", "Gules, a chevron Argent."
"""
from __future__ import annotations

import re
from dataclasses import dataclass

METALS = ("or", "argent")
COLOURS = ("azure", "gules", "vert", "sable", "purpure")
TINCTURES = METALS + COLOURS
ORDINARIES = ("bend", "fess", "pale", "chevron", "cross", "saltire", "chief")

# Words that start constructs that exist in blazon but are not supported yet,
# so the error can say so instead of "unknown tincture".
_UNSUPPORTED_FIELD = {
    "per": "field divisions ('per pale', 'per fess', ...) are not supported yet",
    "quarterly": "quartering is not supported yet",
    "party": "field divisions ('party per pale', ...) are not supported yet",
    "ermine": "furs are not supported yet",
    "vair": "furs are not supported yet",
}


class BlazonError(ValueError):
    """A parse error with the 0-based character position where it was found."""

    def __init__(self, message: str, position: int):
        super().__init__(f"{message} (at character {position + 1})")
        self.message = message
        self.position = position


@dataclass(frozen=True)
class Ordinary:
    kind: str
    tincture: str


@dataclass(frozen=True)
class Arms:
    field: str
    ordinary: Ordinary | None = None

    def to_dict(self) -> dict:
        return {"field": self.field,
                "ordinary": None if self.ordinary is None else
                {"kind": self.ordinary.kind, "tincture": self.ordinary.tincture}}


_TOKEN = re.compile(r"[A-Za-z]+|[,.]|\S")


@dataclass(frozen=True)
class _Tok:
    text: str
    pos: int

    @property
    def word(self) -> str:
        return self.text.lower()


def _tokenize(text: str) -> list[_Tok]:
    return [_Tok(m.group(), m.start()) for m in _TOKEN.finditer(text)]


def _list(options) -> str:
    return ", ".join(sorted(options))


def parse(text: str) -> Arms:
    """Parse blazon text into Arms, or raise BlazonError."""
    toks = _tokenize(text)
    end = len(text.rstrip())
    if toks and toks[-1].text == ".":
        toks = toks[:-1]
    if not toks:
        raise BlazonError("Blazon is empty: start with the tincture of the field, e.g. 'Azure'", 0)

    i = 0

    def peek() -> _Tok | None:
        return toks[i] if i < len(toks) else None

    def expect_tincture(what: str, after: str | None = None) -> str:
        nonlocal i
        t = peek()
        if t is None:
            where = f" after '{after}'" if after else ""
            raise BlazonError(f"Expected a tincture for the {what}{where}. "
                              f"Tinctures: {_list(TINCTURES)}", end)
        if t.word not in TINCTURES:
            hint = _UNSUPPORTED_FIELD.get(t.word) if what == "field" else None
            if hint:
                raise BlazonError(f"'{t.text}': {hint}", t.pos)
            raise BlazonError(f"Unknown tincture '{t.text}' for the {what}. "
                              f"Tinctures: {_list(TINCTURES)}", t.pos)
        i += 1
        return t.word

    field = expect_tincture("field")
    t = peek()
    if t is None:
        return Arms(field)
    if t.text != ",":
        raise BlazonError(f"Expected a comma after the field tincture, found '{t.text}'", t.pos)
    i += 1

    t = peek()
    if t is None:
        raise BlazonError("Expected an ordinary after the comma, e.g. 'a bend Or'", end)
    if t.word not in ("a", "an"):
        if t.word in ORDINARIES:
            raise BlazonError(f"Expected 'a' or 'an' before '{t.text}'", t.pos)
        raise BlazonError(f"Expected 'a' or 'an' and an ordinary, found '{t.text}'", t.pos)
    article = t
    i += 1

    t = peek()
    if t is None:
        raise BlazonError(f"Expected an ordinary after '{article.text}'. "
                          f"Ordinaries: {_list(ORDINARIES)}", end)
    if t.word not in ORDINARIES:
        raise BlazonError(f"Unknown or unsupported ordinary '{t.text}'. "
                          f"Ordinaries: {_list(ORDINARIES)} (charges are not supported yet)", t.pos)
    kind = t.word
    i += 1

    tincture = expect_tincture(kind, after=kind)

    t = peek()
    if t is not None:
        raise BlazonError(f"Unexpected '{t.text}' after the end of the blazon "
                          "(only one ordinary is supported)", t.pos)
    return Arms(field, Ordinary(kind, tincture))
