from __future__ import annotations

import re
from dataclasses import replace

from devkit_storybook.jstext import Span, fields
from devkit_storybook.typefiles import Scope, TypeFiles

CONST = r"\bconst\s+{name}\s*(?::[^=;]*)?=(?!>)\s*(?:(?:[\w$.]+\(\s*)?(\{{)|([\w$.]+)\s*(?:;|\n|$|as\b|satisfies\b))"
PATH = re.compile(r"[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*")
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


def _constant(files: TypeFiles, scope: Scope, depth: int) -> Found | None:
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
