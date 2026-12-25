from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from ui_svelte.css import Declaration, Scope, Statement, sheet, split
from ui_svelte.files import Lines, Place, read, rel
from ui_svelte.markup import only, page
from ui_svelte.packages import SCOPE, find
from ui_svelte.states import STATES, State, unsure, verdict

IMPORT = re.compile(r"""(?:url\(\s*)?(["']?)([^"')\s]+)\1\s*\)?\s*(.*)""", re.S)
IMPORT_LAYER = re.compile(r"layer(?:\(([^)]*)\))?\s*", re.I)
SUPPORTS = re.compile(r"supports\((.*)\)", re.I | re.S)
REMOTE = re.compile(r"[a-z][a-z0-9+.-]*:|//", re.I)
BASE = (f"{SCOPE}css/", f"{SCOPE}tokens/tokens.css")
VAR = re.compile(r"var\(\s*(--[\w-]+)")
LAST = float("inf")


@dataclass(frozen=True)
class Rule:
    name: str
    value: str
    important: bool
    scope: Scope
    place: Place


@dataclass
class Styles:
    root: Path
    rules: list[Rule] = field(default_factory=list)
    layers: list[str] = field(default_factory=list)
    lost: list[tuple[Place, str]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    _open: list[Path] = field(default_factory=list)

    def _layer(self, name: str) -> None:
        parts = name.split(".")
        for size in range(1, len(parts) + 1):
            if (part := ".".join(parts[:size])) not in self.layers:
                self.layers.append(part)

    def rank(self, layer: str | None) -> tuple[float, ...]:
        parts = layer.split(".") if layer else []
        return (*(self.layers.index(".".join(parts[: at + 1])) for at in range(len(parts))), LAST)

    def add(self, text: str, path: str, outer: Scope | None = None) -> None:
        found, lines = sheet(text), Lines(text)
        outer = outer or Scope()
        items: list[Declaration | Statement] = [*found.statements, *found.declarations]
        for item in sorted(items, key=lambda item: item.offset):
            if isinstance(item, Declaration):
                if item.name.startswith("--"):
                    place = Place(path, lines.line(item.offset))
                    scope = _within(outer, item.scope)
                    if scope.layer:
                        self._layer(scope.layer)
                    self.rules.append(Rule(item.name, item.value, item.important, scope, place))
            elif item.name == "layer":
                for name in split(item.text):
                    self._layer(_within(outer, Scope(layer=_joined(item.scope.layer, name))).layer or name)
            elif item.name == "import":
                self._import(item, Place(path, lines.line(item.offset)), outer)

    def _import(self, item: Statement, place: Place, outer: Scope) -> None:
        found = IMPORT.match(item.text)
        path = found.group(2) if found else item.text
        if REMOTE.match(path):
            self.notes.append(f"{place.text()} imports an address, and this command reads files only")
            return
        if path.startswith(BASE):
            return
        here = self.root / place.path
        target = _target(here.parent, path)
        if target is None or not target.is_file():
            self.lost.append((place, path))
        elif target.resolve() not in self._open:
            self.load(target, _within(outer, _import_scope(found.group(3) if found else "", item.offset)))

    def load(self, path: Path, outer: Scope | None = None) -> None:
        text = read(path)
        if path.suffix == ".svelte":
            text = only(text, [tag.body for tag in page(text).blocks("style")])
        self._open.append(path.resolve())
        self.add(text, rel(self.root, path), outer)
        self._open.pop()


def _joined(outer: str | None, inner: str | None) -> str | None:
    return f"{outer}.{inner}" if outer and inner else outer or inner


def _within(outer: Scope, inner: Scope) -> Scope:
    return Scope(inner.selectors, (*outer.conditions, *inner.conditions), _joined(outer.layer, inner.layer))


def _import_scope(rest: str, offset: int) -> Scope:
    found = IMPORT_LAYER.match(rest)
    layer = (found.group(1) or f"(layer at {offset})").strip() if found else None
    rest = rest[found.end() :] if found else rest
    supports = SUPPORTS.match(rest)
    condition = ("supports", supports.group(1)) if supports else ("media", rest.strip())
    return Scope(conditions=(condition,), layer=layer)


def _target(folder: Path, path: str) -> Path | None:
    if path.startswith(("./", "../")):
        return folder / path
    parts = path.split("/")
    size = 2 if path.startswith("@") else 1
    package = find("/".join(parts[:size]), folder)
    inner = "/".join(parts[size:])
    if package is None:
        return folder / path
    named = package.exports.get(f"./{inner}")
    return package.folder / (named if isinstance(named, str) else inner)


@dataclass(frozen=True)
class Value:
    text: str
    places: tuple[Place, ...]
    problem: str = ""


class Cascade:
    def __init__(self, styles: Styles, wanted: Iterable[str]) -> None:
        self.styles = styles
        self.wanted = self._reach(set(wanted))
        self.unread = [
            rule
            for rule in styles.rules
            if rule.name in self.wanted and any(unsure(rule.scope, state) for state in STATES)
        ]

    def _reach(self, names: set[str]) -> set[str]:
        size = -1
        while size != len(names):
            size = len(names)
            names |= {found for rule in self.styles.rules if rule.name in names for found in VAR.findall(rule.value)}
        return names

    def winner(self, name: str, state: State) -> Rule | None:
        best: tuple[tuple[object, ...], Rule] | None = None
        for order, rule in enumerate(self.styles.rules):
            if rule.name != name:
                continue
            hit, weight = verdict(rule.scope, state)
            if not hit:
                continue
            rank = self.styles.rank(rule.scope.layer)
            layer = tuple(-part for part in rank) if rule.important else rank
            key = (rule.important, layer, weight, order)
            if best is None or key > best[0]:
                best = (key, rule)
        return best[1] if best else None

    def value(self, name: str, state: State, seen: tuple[str, ...] = ()) -> Value:
        rule = self.winner(name, state)
        if rule is None:
            return Value("", (), f"{name} has no value")
        if name in seen:
            return Value("", (rule.place,), f"{name} refers to itself")
        return self._filled(rule.value, state, (*seen, name), (rule.place,))

    def _filled(self, text: str, state: State, seen: tuple[str, ...], places: tuple[Place, ...]) -> Value:
        while found := VAR.search(text):
            end = _call_end(text, found.start())
            fallback = text[found.end() : end - 1].strip()
            inner = self.value(found.group(1), state, seen)
            if inner.problem and fallback.startswith(","):
                inner = self._filled(fallback[1:].strip(), state, seen, places)
            if inner.problem:
                return Value("", (*places, *inner.places), inner.problem)
            text = f"{text[: found.start()]}{inner.text}{text[end:]}"
            places = (*places, *inner.places)
        return Value(text.strip(), places)


def _call_end(text: str, start: int) -> int:
    depth = 0
    for at in range(start, len(text)):
        depth += (text[at] == "(") - (text[at] == ")")
        if depth == 0 and text[at] == ")":
            return at + 1
    return len(text)
