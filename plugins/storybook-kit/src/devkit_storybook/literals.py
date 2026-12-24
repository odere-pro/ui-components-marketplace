from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from devkit_storybook.jstext import OPEN, Source, Span, close

LITERAL = re.compile(r"""(["'`])([^"'`\\\n$]*)\1|-?\d+(?:\.\d+)?|true|false|null""")
CONST = re.compile(r"\s+as\s+const$")
PART = re.compile(r"""\s*((["'])[^"'\\\n]*\2|-?\d+(?:\.\d+)?|[A-Za-z_$][\w$]*)\s*(\||$)""")
STOPS = re.compile(r"[()\[\]{};,\n]")
NEXT = re.compile(r"\s*(.?)", re.DOTALL)
WORD = re.compile(r"[A-Za-z_$][\w$]*")
FUNCTION = re.compile(r"=>")
READ_FROM_VALUE = re.compile(r"\b(?:typeof|keyof)\b")
OPEN_TYPE = re.compile(r"\b(?:string|number|unknown|any|object|bigint|symbol)\b")
UNKNOWN_TYPE = re.compile(r"\b[A-Z]")
BOOLEAN = ("true", "false")
UNSET = "undefined"
CONTINUES = ("|", "&", "=", ":")
DEPTH = 4

Look = Callable[[str], "tuple[str, Any] | None"]


def literal(text: str) -> str | None:
    found = LITERAL.fullmatch(CONST.sub("", text.strip()))
    if not found:
        return None
    return f'"{found.group(2)}"' if found.group(1) else found.group()


def value_span(mask: str, start: int, end: int) -> Span:
    depth = 0
    for found in STOPS.finditer(mask, start, end):
        char = found.group()
        if char in "()[]{}":
            depth += 1 if char in OPEN else -1
            if depth < 0:
                return start, found.start()
        elif depth == 0 and (char in ";," or ends(mask, start, found.start())):
            return start, found.start()
    return start, end


def ends(mask: str, start: int, at: int) -> bool:
    before = mask[start:at].strip()
    follows = NEXT.match(mask, at)
    return bool(before) and not before.endswith(CONTINUES) and not (follows and follows.group(1) in ("|", "&"))


def after(mask: str, start: int) -> int:
    return min(close(mask, start) + 1, len(mask))


def alias(src: Source, name: str) -> str | None:
    found = list(re.finditer(rf"\btype\s+{re.escape(name)}\s*=", src.mask))
    if len(found) != 1:
        return None
    begin, end = value_span(src.mask, found[0].end(), len(src.mask))
    return src.code[begin:end]


def _own(src: Source) -> Look:
    def look(word: str) -> tuple[str, Look] | None:
        text = alias(src, word)
        return (text, look) if text else None

    return look


def _words(word: str, look: Look, depth: int) -> list[str] | None:
    if word == "boolean":
        return list(BOOLEAN)
    if word in (*BOOLEAN, "null", UNSET):
        return [word]
    found = look(word) if depth < DEPTH else None
    return _union(found[0], found[1], depth + 1) if found else None


def _union(text: str, look: Look, depth: int) -> list[str] | None:
    out: list[str] = []
    rest = text.strip().removeprefix("|").rstrip()
    pos = 0
    while pos < len(rest):
        found = PART.match(rest, pos)
        if not found:
            return None
        part = found.group(1)
        values = _words(part, look, depth) if WORD.fullmatch(part) else [literal(part) or part]
        if values is None:
            return None
        out += values
        pos = found.end()
    return list(dict.fromkeys(out)) or None


def union(src: Source, text: str, look: Look | None = None) -> list[str] | None:
    return _union(text, look or _own(src), 0)


def is_open(text: str) -> bool:
    if FUNCTION.search(text):
        return True
    return not READ_FROM_VALUE.search(text) and bool(OPEN_TYPE.search(text) or not UNKNOWN_TYPE.search(text))
