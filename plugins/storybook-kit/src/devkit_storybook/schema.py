from __future__ import annotations

import re

from devkit_storybook.jstext import Source, Span, elements, fields
from devkit_storybook.literals import BOOLEAN, UNSET, after, literal
from devkit_storybook.typefiles import Scope, TypeFiles
from devkit_storybook.values import DEPTH, PATH, Found, expression, key, reference

INFERRED = re.compile(r"(?:[\w$.]*(?:[Ii]nfer|PropsOf)\w*|z\.input|z\.output)\s*<\s*typeof\s+([\w$]+)\s*>")
PROPS = "props"
LIST = r"\bconst\s+{name}\b\s*(?::[^=;]*)?=\s*(\[)"
CALL = re.compile(r"\s*(?:[\w$]+\.)*([\w$]+)\s*(\()")
CHAIN = re.compile(r"\s*\.\s*([\w$]+)\s*(\()")
WORD = re.compile(r"[A-Za-z_$][\w$]*")
CHOICES = frozenset({"enum", "oneOf", "picklist"})
OPEN = frozenset({"string", "number", "listOf", "array", "shape", "object", "mapOf", "record", "date", "func", "any"})
MAYBE = frozenset({"optional", "exactOptional", "nullish"})
SPREAD = "..."
SILENT = frozenset({"describe", "meta", "readonly", "min", "max", "trim", "int"})

Place = tuple[Source, Span]


def inferred(text: str) -> str | None:
    found = INFERRED.fullmatch(text.strip())
    return found.group(1) if found else None


def _field(files: TypeFiles, scope: Scope, span: Span) -> Place:
    for _ in range(DEPTH):
        text = scope.src.code[slice(*span)].strip()
        found = expression(files, scope, text) if PATH.fullmatch(text) else None
        if found is None:
            break
        scope, span = found
    return scope.src, span


def _fields(files: TypeFiles, at: Found, depth: int = 0) -> tuple[dict[str, Place], list[str]]:
    scope, start = at
    out: dict[str, Place] = {}
    more: list[str] = []
    for span in elements(scope.src, start):
        text = scope.src.code[slice(*span)].strip()
        if not text.startswith(SPREAD):
            continue
        name = text.removeprefix(SPREAD).strip()
        target = reference(files, scope, name) if depth < DEPTH and PATH.fullmatch(name) else None
        places, others = _fields(files, target, depth + 1) if target else ({}, [text])
        out |= places
        more += others
    return out | {name: _field(files, scope, span) for name, span in fields(scope.src, start).items()}, more


def members(files: TypeFiles, scope: Scope, name: str) -> tuple[dict[str, Place], list[str]] | None:
    whole = reference(files, scope, name)
    found = (key(files, whole, PROPS) or whole) if whole else None
    return _fields(files, found) if found else None


def _list(src: Source, span: Span) -> int | None:
    text = src.code[slice(*span)].strip()
    if text.startswith("["):
        return src.mask.index("[", span[0])
    if not WORD.fullmatch(text):
        return None
    found = list(re.finditer(LIST.format(name=re.escape(text)), src.mask))
    return found[0].start(1) if len(found) == 1 else None


def _choices(src: Source, given: list[Span]) -> list[str] | None:
    start = _list(src, given[0]) if given else None
    if start is None:
        return None
    values = [literal(src.code[slice(*span)]) for span in elements(src, start)]
    return [value for value in values if value] if values and all(values) else None


def _base(src: Source, name: str, given: list[Span]) -> tuple[list[str] | None, bool]:
    if name in CHOICES:
        return _choices(src, given), False
    if name == "boolean":
        return list(BOOLEAN), False
    if name in MAYBE and given:
        values, opened = values_of(src, given[0])
        return [*values, UNSET] if values else None, opened
    return None, name in OPEN


def values_of(src: Source, span: Span) -> tuple[list[str] | None, bool]:
    call = CALL.match(src.mask, *span)
    if not call:
        return None, False
    values, opened = _base(src, call.group(1), elements(src, call.start(2)))
    pos = after(src.mask, call.start(2))
    while link := CHAIN.match(src.mask, pos, span[1]):
        if link.group(1) in MAYBE and values:
            values = [*values, UNSET]
        elif link.group(1) not in SILENT | MAYBE:
            return None, opened
        pos = after(src.mask, link.start(2))
    return (None, False) if src.mask[pos : span[1]].strip() else (values, opened)
