from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

from devkit_storybook.files import normal, read
from devkit_storybook.imports import STATEMENT, package_name
from devkit_storybook.jstext import Source, source
from devkit_storybook.packages import package_json

SCRIPT = re.compile(r"(?:\.d)?\.[cm]?[jt]sx?$")
SUFFIXES = (".ts", ".tsx", ".d.ts", ".mts", ".d.mts", ".cts", ".d.cts")
DECLARED = r"\b(?:interface\s+{name}\b|(?:type|const)\s+{name}\s*(?=[<=:]))"
EXPORTED = r"\bexport\s+(?:declare\s+)?(?:abstract\s+)?" + DECLARED
LISTED = re.compile(r"\bexport\s+(?:type\s+)?\{([^{}]*)\}(?!\s*from\b)")
ANY_EXPORT = re.compile(r"\bexport\b")
ITEM = re.compile(r"(?:type\s+)?([\w$]+)(?:\s+as\s+([\w$]+))?")
STAR = re.compile(r"\s*(?:type\s+)?\*\s*")
OUTPUT = re.compile(r"^(?:\./)?[\w-]+/")
ENTRIES = ("index.d.ts", "src/index.ts", "src/index.tsx")
CONDITIONS = ("types", "import", "default", "require")
DEPTH = 8


@dataclass(frozen=True)
class Scope:
    path: Path
    src: Source
    name: str


Alias = Callable[[Path, str], list[Path]]


def _targets(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key in CONDITIONS:
            yield from _targets(value.get(key))


def _items(clause: str) -> Iterator[tuple[str, str]]:
    begin, end = clause.find("{"), clause.rfind("}")
    for part in clause[begin + 1 : end].split(",") if 0 <= begin < end else []:
        found = ITEM.fullmatch(part.strip())
        if found:
            yield found.group(1), found.group(2) or found.group(1)


def _file(base: Path) -> Path | None:
    bare = SCRIPT.sub("", str(base))
    tries = [Path(f"{bare}{end}") for end in SUFFIXES]
    if bare == str(base):
        tries += [base / f"index{end}" for end in SUFFIXES]
    return next((path for path in tries if path.is_file()), None)


def _entry(folder: Path, inner: str) -> Path | None:
    data = package_json(folder)
    exports = data.get("exports")
    listed = exports.get(f"./{inner}" if inner else ".") if isinstance(exports, dict) else None
    named = [*_targets(listed), *([] if inner else _targets(data.get("types") or data.get("typings")))]
    built = [folder / name for name in named]
    if "node_modules" not in folder.parts:
        built = [folder / OUTPUT.sub("src/", name) for name in named] + built
    others = [folder / inner] if inner else [folder / name for name in ENTRIES]
    return next((path for base in (*built, *others) if (path := _file(base))), None)


def _declares(scope: Scope, inside: bool) -> bool:
    name, mask = re.escape(scope.name), scope.src.mask
    if not re.search(DECLARED.format(name=name), mask):
        return False
    listed = {part.split()[-1] for found in LISTED.findall(mask) for part in found.split(",") if part.strip()}
    seen = scope.name in listed or re.search(EXPORTED.format(name=name), mask) or not ANY_EXPORT.search(mask)
    return inside or bool(seen)


class TypeFiles:
    def __init__(self, sources: dict[Path, Source], alias: Alias) -> None:
        self.sources = sources
        self.alias = alias
        self.loaded: dict[Path, Source] = {}

    def _source(self, path: Path) -> Source:
        if path in self.sources:
            return self.sources[path]
        if path not in self.loaded:
            self.loaded[path] = source(path.name, read(path))
        return self.loaded[path]

    def _package(self, origin: Path, spec: str) -> Path | None:
        name = package_name(spec)
        for folder in origin.parents:
            found = folder / "node_modules" / name
            if (found / "package.json").is_file():
                return _entry(found.resolve(), spec.removeprefix(name).strip("/"))
        return None

    def _open(self, origin: Path, spec: str) -> Path | None:
        if spec.startswith("."):
            return _file(normal(origin.parent / spec))
        aliased = self.alias(origin, spec)
        return aliased[0] if len(aliased) == 1 else self._package(origin, spec)

    def find(self, scope: Scope, depth: int = 0) -> Scope | None:
        if depth > DEPTH:
            return None
        stars = []
        for found in STATEMENT.finditer(scope.src.code):
            clause, spec = found.groups()
            if found.group().startswith("export") and STAR.fullmatch(clause):
                stars.append(spec)
            for original, local in _items(clause):
                if local == scope.name:
                    return self._step(scope, spec, original, depth)
        if _declares(scope, inside=depth == 0):
            return scope
        return next((hit for spec in stars if (hit := self._step(scope, spec, scope.name, depth))), None)

    def _step(self, scope: Scope, spec: str, name: str, depth: int) -> Scope | None:
        path = self._open(scope.path, spec)
        return self.find(Scope(path, self._source(path), name), depth + 1) if path else None
