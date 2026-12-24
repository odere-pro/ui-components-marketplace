from __future__ import annotations

import re
from dataclasses import dataclass, field

from devkit_storybook.jstext import OPEN, Span, close
from devkit_storybook.literals import Look, alias, ends, is_open, union, value_span
from devkit_storybook.schema import inferred, members, values_of
from devkit_storybook.typefiles import Scope, TypeFiles

INTERFACE = r"\binterface\s+{name}\b\s*(?:<[^{{}}]*?>)?\s*(\bextends\b|\{{)"
ALIAS = r"\btype\s+{name}\s*(?:<[^={{}}]*>)?\s*=(?!>)"
MEMBER = re.compile(r"""\s*(?:readonly\s+)?(["']?)([\w$-]+)\1\s*(\??)\s*:""")
STOPS = re.compile(r"=>|[()\[\]{}<>;,&|\n]")
WORD = re.compile(r"[A-Za-z_$][\w$]*")
OPENS = OPEN | {"<"}
CLOSES = frozenset(")]}>")
DEPTH = 6


@dataclass(frozen=True)
class Member:
    values: tuple[str, ...]
    optional: bool
    open: bool


@dataclass
class Body:
    members: dict[str, Member] = field(default_factory=dict)
    more: list[str] = field(default_factory=list)

    def under(self, over: Body) -> Body:
        return Body({**self.members, **over.members}, [*self.more, *over.more])


def _look(files: TypeFiles, scope: Scope) -> Look:
    def look(word: str) -> tuple[str, Look] | None:
        found = files.find(Scope(scope.path, scope.src, word))
        text = alias(found.src, found.name) if found else None
        return (text, _look(files, found)) if found and text else None

    return look


def block(files: TypeFiles, scope: Scope, start: int) -> Body:
    src, look = scope.src, _look(files, scope)
    out: dict[str, Member] = {}
    end, pos = close(src.mask, start), start + 1
    while pos < end:
        found = MEMBER.match(src.code, pos, end)
        _, stop = value_span(src.mask, found.end() if found else pos, end)
        if found:
            text = src.code[found.end() : stop]
            values = union(src, text, look)
            out[found.group(2)] = Member(tuple(values or ()), bool(found.group(3)), not values and is_open(text))
        pos = stop + 1
    return Body(out)


def _schema(files: TypeFiles, scope: Scope, name: str) -> Body | None:
    found = members(files, scope, name)
    if found is None:
        return None
    places, more = found
    out = {}
    for name, (src, span) in places.items():
        values, opened = values_of(src, span)
        out[name] = Member(tuple(values or ()), False, opened)
    return Body(out, more)


def _stops(mask: str, begin: int, at: int, char: str, split: str) -> bool:
    return char == ";" or (char == "\n" and ends(mask, begin, at)) or (split == "," and char == "{")


def _parts(mask: str, start: int, split: str) -> list[Span] | None:
    out: list[Span] = []
    depth, begin = 0, start
    for found in STOPS.finditer(mask, start):
        char, at = found.group(), found.start()
        if depth == 0 and _stops(mask, start, at, char, split):
            return [*out, (begin, at)]
        if depth == 0 and char == split:
            out.append((begin, at))
            begin = found.end()
        elif depth == 0 and char in "|,":
            return None
        depth += (char in OPENS) - (char in CLOSES)
    return [*out, (begin, len(mask))]


def _part(files: TypeFiles, scope: Scope, span: Span, depth: int) -> Body | None:
    text = scope.src.code[slice(*span)].strip()
    if text.startswith("{"):
        return block(files, scope, scope.src.mask.index("{", span[0]))
    if WORD.fullmatch(text):
        return named(files, Scope(scope.path, scope.src, text), depth + 1)
    value = inferred(text)
    return _schema(files, scope, value) if value else None


def _joined(files: TypeFiles, scope: Scope, spans: list[Span], depth: int) -> tuple[Body, bool]:
    out, known = Body(), False
    for span in spans:
        part = _part(files, scope, span, depth)
        known = known or part is not None
        out = out.under(part or Body(more=[" ".join(scope.src.code[slice(*span)].split())]))
    return out, known


def _interface(files: TypeFiles, scope: Scope, found: re.Match[str], depth: int) -> Body | None:
    if found.group(1) == "{":
        return block(files, scope, found.start(1))
    spans = _parts(scope.src.mask, found.end(), ",")
    start = scope.src.mask.find("{", spans[-1][1]) if spans else -1
    if not spans or start < 0:
        return None
    return _joined(files, scope, spans, depth)[0].under(block(files, scope, start))


def named(files: TypeFiles, scope: Scope, depth: int = 0) -> Body | None:
    hit = files.find(scope) if depth < DEPTH else None
    if hit is None:
        return None
    name = re.escape(hit.name)
    interfaces = list(re.finditer(INTERFACE.format(name=name), hit.src.mask))
    aliases = list(re.finditer(ALIAS.format(name=name), hit.src.mask))
    if len(interfaces) + len(aliases) != 1:
        return None
    if interfaces:
        return _interface(files, hit, interfaces[0], depth)
    spans = _parts(hit.src.mask, aliases[0].end(), "&")
    out, known = _joined(files, hit, spans, depth) if spans else (Body(), False)
    return out if known else None
