from __future__ import annotations

import re
from dataclasses import replace

from devkit_storybook.jstext import Span, fields
from devkit_storybook.literals import value_span
from devkit_storybook.typefiles import Scope, TypeFiles

CONST = r"\bconst\s+{name}\s*(?::[^=;]*)?=(?!>)\s*(?:(?:[\w$.]+\(\s*)?(\{{)|([\w$.]+)\s*(?:;|\n|$|as\b|satisfies\b))"
PATH = re.compile(r"[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*")
TAKEN = re.compile(r"^(?:export\s+)?const\s*\{([^{}]*)\}\s*=\s*([\w$.]+)\s*(?:;|\n|$)", re.MULTILINE)
TAKEN_NAME = re.compile(r"([\w$]+)(?:\s*:\s*([\w$]+))?")
ASSIGNED = r"\bconst\s+{name}\s*(?::[^=;]*)?=(?!>)"
CAST = re.compile(r"\s+(?:as|satisfies)\s.*", re.DOTALL)
DEPTH = 6

Found = tuple[Scope, int]


def key(files: TypeFiles, at: Found, name: str, depth: int = 0) -> Found | None:
    scope, start = at
    span = fields(scope.src, start).get(name)
    return resolve(files, scope, span, depth + 1) if span else None


def resolve(files: TypeFiles, scope: Scope, span: Span, depth: int = 0) -> Found | None:
    text = CAST.sub("", scope.src.code[slice(*span)].strip())
    if text.startswith("{"):
        return scope, scope.src.mask.index("{", span[0])
    return reference(files, scope, text, depth) if PATH.fullmatch(text) else None


def _taken(scope: Scope) -> str | None:
    paths = [
        f"{found.group(2)}.{name.group(1)}"
        for found in TAKEN.finditer(scope.src.mask)
        for part in found.group(1).split(",")
        if (name := TAKEN_NAME.fullmatch(part.strip())) and (name.group(2) or name.group(1)) == scope.name
    ]
    return paths[0] if len(paths) == 1 else None


def _constant(files: TypeFiles, scope: Scope, depth: int) -> Found | None:
    if depth <= DEPTH and (taken := _taken(scope)):
        return reference(files, scope, taken, depth + 1)
    hit = files.find(scope)
    if hit is None or depth > DEPTH:
        return None
    found = list(re.finditer(CONST.format(name=re.escape(hit.name)), hit.src.mask))
    if len(found) != 1:
        return None
    if found[0].group(1):
        return hit, found[0].start(1)
    return reference(files, hit, found[0].group(2), depth + 1)


def reference(files: TypeFiles, scope: Scope, text: str, depth: int = 0) -> Found | None:
    first, *names = text.split(".")
    at = _constant(files, replace(scope, name=first), depth)
    for name in names:
        at = key(files, at, name, depth) if at else None
    return at


def expression(files: TypeFiles, scope: Scope, text: str, depth: int = 0) -> tuple[Scope, Span] | None:
    if depth > DEPTH:
        return None
    path, _, name = text.rpartition(".")
    if path:
        at = reference(files, scope, path, depth)
        span = fields(at[0].src, at[1]).get(name) if at else None
        return (at[0], span) if at and span else None
    named = replace(scope, name=name)
    if taken := _taken(named):
        return expression(files, scope, taken, depth + 1)
    hit = files.find(named)
    found = list(re.finditer(ASSIGNED.format(name=re.escape(hit.name)), hit.src.mask)) if hit else []
    if hit is None or len(found) != 1:
        return None
    return hit, value_span(hit.src.mask, found[0].end(), len(hit.src.mask))
