from __future__ import annotations

import json
import os
import re
import tomllib
from collections import Counter
from collections.abc import Callable, Iterator
from pathlib import Path

from ui_astro.docs_facts import rows
from ui_astro.files import plural, read, rel

KINDS = ("tasks", "command line", "API schema", "results", "test results", "documents")
SKIP = frozenset(["node_modules", "dist", "build", "coverage", "target", "vendor", "venv", "__pycache__"])
METHODS = frozenset(["get", "put", "post", "delete", "options", "head", "patch", "trace"])
TARGET = re.compile(r"^([A-Za-z0-9][^:=#%\t]*?)\s*::?(?!=)", re.M)
SUITE = re.compile(r"\s*(?:<\?xml[^>]*\?>\s*)?<testsuites?\b")
Row = tuple[str, str]


def _files(root: Path) -> list[Path]:
    out: list[Path] = []
    for here, names, files in os.walk(root):
        names[:] = [name for name in names if name not in SKIP and not name.startswith(".")]
        out.extend(Path(here) / name for name in files)
    return sorted(out)


def _makefile(text: str) -> Iterator[Row]:
    yield "tasks", plural(len({name for hit in TARGET.findall(text) for name in hit.split()}), "target")


def _package(text: str) -> Iterator[Row]:
    data = json.loads(text)
    scripts, commands = data.get("scripts") or {}, data.get("bin") or {}
    if scripts:
        yield "tasks", plural(len(scripts), "script")
    if commands:
        yield "command line", plural(1 if isinstance(commands, str) else len(commands), "command")


def _python(text: str) -> Iterator[Row]:
    data = tomllib.loads(text)
    poetry = data.get("tool", {}).get("poetry", {}).get("scripts", {})
    commands = {**data.get("project", {}).get("scripts", {}), **poetry}
    if commands:
        yield "command line", plural(len(commands), "command")


def _schema(text: str) -> Iterator[Row]:
    paths = json.loads(text).get("paths", {})
    count = sum(len(METHODS & set(path)) for path in paths.values())
    yield "API schema", f"{plural(len(paths), 'path')} with {plural(count, 'operation')}"


def _results(text: str) -> Iterator[Row]:
    yield "results", plural(len(rows(text)), "result")


def _tests(text: str) -> Iterator[Row]:
    if SUITE.match(text):
        tests, failures = (len(re.findall(rf"<{tag}\b", text)) for tag in ("testcase", "failure"))
        yield "test results", f"{plural(tests, 'test')} with {plural(failures, 'failure')}"


def _seen(kind: str) -> Callable[[str], Iterator[Row]]:
    return lambda _: iter([(kind, "found, not counted")])


READERS: tuple[tuple[str, Callable[[str], Iterator[Row]]], ...] = (
    (r"(GNU)?[Mm]akefile", _makefile),
    (r"package\.json", _package),
    (r"pyproject\.toml", _python),
    (r".*(openapi|swagger).*\.json", _schema),
    (r".*(openapi|swagger).*\.ya?ml", _seen("API schema")),
    (r"[Jj]ustfile|Taskfile\.ya?ml", _seen("tasks")),
    (r"results\.json", _results),
    (r".*\.xml", _tests),
)


def sources(root: Path) -> tuple[list[str], bool]:
    found: dict[str, list[str]] = {kind: [] for kind in KINDS}
    faults, files = [], _files(root)
    for path in files:
        for pattern, reader in READERS:
            if not re.fullmatch(pattern, path.name):
                continue
            try:
                for kind, text in reader(read(path)):
                    found[kind].append(f"{rel(root, path)}, {text}")
            except (ValueError, AttributeError, TypeError):
                faults.append(f"cannot read: {rel(root, path)}")
    folders = Counter(rel(root, path.parent) for path in files if path.suffix in {".md", ".mdx"})
    found["documents"] = [f"{name}, {plural(number, 'file')}" for name, number in sorted(folders.items())]
    lines = [f"{kind}: {item}" for kind in KINDS for item in found[kind] or ["none found"]]
    count, empty = sum(map(len, found.values())), sum(not items for items in found.values())
    lost = f"{plural(empty, 'kind')} with none"
    return [*lines, *faults, f"docs sources: {plural(count, 'source')}, {lost}"], bool(count) and not faults
