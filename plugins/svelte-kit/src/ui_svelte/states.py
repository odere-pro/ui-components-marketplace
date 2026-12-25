from __future__ import annotations

import re
from dataclasses import dataclass

from ui_svelte.css import Scope, split

DARK, LIGHT = "dark", "light"
SCHEME = re.compile(r"\(\s*prefers-color-scheme\s*:\s*(dark|light)\s*\)", re.I)
MEDIA_TYPES = {"all": True, "screen": True, "print": False}
AND = re.compile(r"\s+and\s+", re.I)
PIECE = re.compile(
    r"""(?P<root>:root)|(?P<html>html(?![\w-]))|(?P<any>\*)
    |\[\s*data-mode\s*(?:=\s*(?P<quote>["']?)(?P<mode>[\w-]*)(?P=quote)\s*)?(?P<attribute>\])
    |:(?P<group>not|is|where)\(""",
    re.X | re.I,
)
Specificity = tuple[int, int, int]
Verdict = tuple[bool | None, Specificity]
CLASS: Specificity = (0, 1, 0)
TYPE: Specificity = (0, 0, 1)
NONE: Specificity = (0, 0, 0)


@dataclass(frozen=True)
class State:
    name: str
    scheme: str
    system: str
    mode: str | None


STATES = (
    State("system dark", DARK, DARK, None),
    State("system light", LIGHT, LIGHT, None),
    State("data-mode dark", DARK, DARK, DARK),
    State("data-mode dark", DARK, LIGHT, DARK),
    State("data-mode light", LIGHT, LIGHT, LIGHT),
    State("data-mode light", LIGHT, DARK, LIGHT),
)
NAMES = tuple(dict.fromkeys(state.name for state in STATES))


def _both(values: list[bool | None]) -> bool | None:
    if False in values:
        return False
    return None if None in values else True


def _either(values: list[bool | None]) -> bool | None:
    if True in values:
        return True
    return None if None in values else False


def _query(text: str, system: str) -> bool | None:
    negated = re.match(r"(not|only)\s+(?=[a-z])", text, re.I)
    values: list[bool | None] = []
    for part in AND.split(text[negated.end() :] if negated else text):
        scheme = SCHEME.fullmatch(part.strip())
        values.append(scheme.group(1).lower() == system if scheme else MEDIA_TYPES.get(part.strip().lower()))
    value = _both(values)
    return not value if negated and negated.group(1).lower() == "not" and value is not None else value


def media(text: str, system: str) -> bool | None:
    return _either([_query(part, system) for part in split(text)]) if text.strip() else True


def _condition(kind: str, text: str, state: State) -> bool | None:
    return media(text, state.system) if kind == "media" else None


def _close(text: str, start: int) -> int:
    depth = 1
    for at in range(start, len(text)):
        depth += (text[at] == "(") - (text[at] == ")")
        if depth == 0:
            return at
    return len(text)


def _group(kind: str, body: str, state: State) -> Verdict:
    found = [selector(part, state) for part in split(body)]
    value = _either([verdict for verdict, _ in found])
    weight = NONE if kind == "where" else max((spec for _, spec in found), default=NONE)
    if kind == "not":
        value = None if value is None else not value
    return value, weight


def _piece(found: re.Match[str], state: State) -> Verdict:
    if found["attribute"]:
        wanted = found["mode"]
        return (state.mode is not None if wanted is None else state.mode == wanted), CLASS
    if found["root"]:
        return True, CLASS
    return True, TYPE if found["html"] else NONE


def selector(text: str, state: State) -> Verdict:
    values: list[bool | None] = []
    total = NONE
    text, at = text.strip(), 0
    while at < len(text):
        found = PIECE.match(text, at)
        if not found:
            return None, total
        if found["group"]:
            end = _close(text, found.end())
            verdict, weight = _group(found["group"].lower(), text[found.end() : end], state)
            at = end + 1
        else:
            verdict, weight = _piece(found, state)
            at = found.end()
        values.append(verdict)
        total = (total[0] + weight[0], total[1] + weight[1], total[2] + weight[2])
    return _both(values), total


def _outside(scope: Scope, state: State) -> bool | None:
    return _both([_condition(kind, text, state) for kind, text in scope.conditions])


def verdict(scope: Scope, state: State) -> Verdict:
    found = [selector(part, state) for part in scope.selectors]
    weight = max((weight for value, weight in found if value), default=NONE)
    return _both([_outside(scope, state), _either([value for value, _ in found])]), weight


def unsure(scope: Scope, state: State) -> bool:
    outside = _outside(scope, state)
    values = [selector(part, state)[0] for part in scope.selectors]
    return outside is not False and (None in values or (outside is None and True in values))
