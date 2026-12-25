from __future__ import annotations

import re
from dataclasses import dataclass, field

from ui_svelte.scan import STRINGS, blank

COMMENT = re.compile(r"/\*.*?(?:\*/|\Z)", re.S)
STOP = re.compile(r"[;{}\"'(]")
IMPORTANT = re.compile(r"\s*!\s*important\s*$", re.I)
AT_RULE = re.compile(r"@([\w-]+)\s*(.*)", re.S)
OPAQUE = frozenset({"font-face", "keyframes", "-webkit-keyframes", "property", "counter-style", "font-feature-values"})


@dataclass(frozen=True)
class Scope:
    selectors: tuple[str, ...] = ()
    conditions: tuple[tuple[str, str], ...] = ()
    layer: str | None = None


@dataclass(frozen=True)
class Declaration:
    name: str
    value: str
    important: bool
    scope: Scope
    offset: int


@dataclass(frozen=True)
class Statement:
    name: str
    text: str
    scope: Scope
    offset: int


@dataclass
class Sheet:
    declarations: list[Declaration] = field(default_factory=list)
    statements: list[Statement] = field(default_factory=list)
    selectors: list[tuple[str, int]] = field(default_factory=list)


def split(text: str, mark: str = ",") -> list[str]:
    out, depth, start, at = [], 0, 0, 0
    while at < len(text):
        found = STRINGS[text[at]].match(text, at) if text[at] in STRINGS else None
        if found:
            at = found.end()
            continue
        depth += (text[at] in "([") - (text[at] in ")]")
        if text[at] == mark and depth == 0:
            out.append(text[start:at])
            start = at + 1
        at += 1
    return [part.strip() for part in [*out, text[start:]] if part.strip()]


def _end_of_group(text: str, start: int) -> int:
    depth, at = 0, start
    while at < len(text):
        found = STRINGS[text[at]].match(text, at) if text[at] in STRINGS else None
        if found:
            at = found.end()
            continue
        depth += (text[at] == "(") - (text[at] == ")")
        at += 1
        if depth == 0:
            return at
    return at


def _stop(text: str, at: int) -> int:
    while found := STOP.search(text, at):
        char = found.group()
        if char in ";{}":
            return found.start()
        if char == "(":
            at = _end_of_group(text, found.start())
        else:
            string = STRINGS[char].match(text, found.start())
            at = string.end() if string else found.end()
    return len(text)


def _nested(parents: tuple[str, ...], prelude: str) -> tuple[str, ...]:
    own = split(prelude)
    if not parents:
        return tuple(own)
    return tuple(item.replace("&", parent) if "&" in item else f"{parent} {item}" for parent in parents for item in own)


def _layer(outer: str | None, name: str, offset: int) -> str:
    own = name or f"(layer at {offset})"
    return f"{outer}.{own}" if outer else own


class _Reader:
    def __init__(self, text: str) -> None:
        self.text = COMMENT.sub(lambda found: blank(found.group()), text)
        self.sheet = Sheet()

    def read(self, at: int, scope: Scope) -> int:
        while at < len(self.text):
            end = _stop(self.text, at)
            part = self.text[at:end]
            start = at + len(part) - len(part.lstrip())
            char = self.text[end : end + 1]
            if char == "{":
                at = self._block(part.strip(), start, end + 1, scope)
                continue
            self._line(part.strip(), start, scope)
            at = end + 1
            if char == "}":
                return at
        return at

    def _line(self, part: str, start: int, scope: Scope) -> None:
        found = AT_RULE.match(part)
        if found:
            self.sheet.statements.append(Statement(found.group(1).lower(), found.group(2).strip(), scope, start))
            return
        name, colon, value = part.partition(":")
        if colon and name.strip():
            name = name.strip()
            shown = name if name.startswith("--") else name.lower()
            text = IMPORTANT.sub("", value).strip()
            strong = IMPORTANT.search(value) is not None
            self.sheet.declarations.append(Declaration(shown, text, strong, scope, start))

    def _block(self, prelude: str, start: int, at: int, scope: Scope) -> int:
        found = AT_RULE.match(prelude)
        if not found:
            self.sheet.selectors.append((prelude, start))
            return self.read(at, Scope(_nested(scope.selectors, prelude), scope.conditions, scope.layer))
        name, text = found.group(1).lower(), found.group(2).strip()
        if name in OPAQUE:
            return self._skip(at)
        if name == "layer":
            self.sheet.statements.append(Statement(name, text, scope, start))
            return self.read(at, Scope(scope.selectors, scope.conditions, _layer(scope.layer, text, start)))
        return self.read(at, Scope(scope.selectors, (*scope.conditions, (name, text)), scope.layer))

    def _skip(self, at: int) -> int:
        depth = 1
        while at < len(self.text) and depth:
            at = _stop(self.text, at)
            depth += {"{": 1, "}": -1}.get(self.text[at : at + 1], 0)
            at += 1
        return at


def sheet(text: str) -> Sheet:
    reader = _Reader(text)
    at = 0
    while at < len(text):
        at = reader.read(at, Scope())
    return reader.sheet
