from __future__ import annotations

import json
import os
import re
import tomllib
from collections import Counter
from collections.abc import Callable, Iterator
from pathlib import Path

from ui_docs.files import plural, read, rel
from ui_docs.project import repository, rows

KINDS = (
    "readme",
    "tasks",
    "command line",
    "API schema",
    "MCP server",
    "results",
    "test results",
    "decisions",
    "diagrams",
    "documents",
    "app",
    "repository",
)
SCOPE = "@odere-pro/ui-components-kit-"
FRAMEWORKS = (("astro", "astro"), ("@sveltejs/kit", "svelte"), ("svelte", "svelte"), ("react", "react"))
SERVERS = ("mcp", "fastmcp", "@modelcontextprotocol/sdk")
RECORDS = frozenset(["adr", "adrs", "decisions"])
DRAWINGS = frozenset([".mmd", ".puml", ".plantuml", ".d2", ".drawio", ".excalidraw"])
PICTURES = frozenset([".svg", ".png"])
README = re.compile(r"readme(\.\w+)?", re.I)
NEED = re.compile(r"[A-Za-z0-9_.-]+")
SKIP = frozenset(["node_modules", "dist", "build", "coverage", "target", "vendor", "venv", "__pycache__"])
METHODS = frozenset(["get", "put", "post", "delete", "options", "head", "patch", "trace"])
TARGET = re.compile(r"^([A-Za-z0-9][^:=#%\t\n]*?)[ ]*::?(?!=)", re.M)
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


def _needs(names: set[str]) -> Iterator[Row]:
    kind = next((name for package, name in FRAMEWORKS if package in names), "")
    if kind:
        library = f"{SCOPE}{kind}"
        yield "app", f"{kind} with {library}" if library in names else f"{kind} with no @odere-pro library"
    yield from (("MCP server", f"needs {name}") for name in SERVERS if name in names)


def _package(text: str) -> Iterator[Row]:
    data = json.loads(text)
    scripts, commands = data.get("scripts") or {}, data.get("bin") or {}
    if scripts:
        yield "tasks", plural(len(scripts), "script")
    if commands:
        yield "command line", plural(1 if isinstance(commands, str) else len(commands), "command")
    yield from _needs({*(data.get("dependencies") or {}), *(data.get("devDependencies") or {})})


def _python(text: str) -> Iterator[Row]:
    data = tomllib.loads(text)
    poetry = data.get("tool", {}).get("poetry", {}).get("scripts", {})
    commands = {**data.get("project", {}).get("scripts", {}), **poetry}
    if commands:
        yield "command line", plural(len(commands), "command")
    names = [NEED.match(str(need)) for need in data.get("project", {}).get("dependencies", [])]
    yield from _needs({hit[0].lower() for hit in names if hit} - {name for name, _ in FRAMEWORKS})


def _servers(text: str) -> Iterator[Row]:
    yield "MCP server", plural(len(json.loads(text).get("mcpServers") or {}), "server")


def _schema(text: str) -> Iterator[Row]:
    data = json.loads(text)
    if not {"openapi", "swagger"} & set(data):
        return
    paths = data.get("paths", {})
    count = sum(len(METHODS & set(path)) for path in paths.values())
    yield "API schema", f"{plural(len(paths), 'path')} with {plural(count, 'operation')}"


def _results(text: str) -> Iterator[Row]:
    yield "results", plural(len(rows(text)), "result")


def _tests(text: str) -> Iterator[Row]:
    if SUITE.match(text):
        tests, failures = (len(re.findall(rf"<(?:{tags})\b", text)) for tags in ("testcase", "failure|error"))
        yield "test results", f"{plural(tests, 'test')} with {plural(failures, 'failure')}"


def _seen(kind: str) -> Callable[[str], Iterator[Row]]:
    return lambda _: iter([(kind, "found, not counted")])


READERS: tuple[tuple[str, str, Callable[[str], Iterator[Row]]], ...] = (
    ("tasks", r"(GNU)?[Mm]akefile", _makefile),
    ("tasks", r"package\.json", _package),
    ("MCP server", r"\.mcp\.json", _servers),
    ("command line", r"pyproject\.toml", _python),
    ("API schema", r".*(openapi|swagger).*\.json", _schema),
    ("API schema", r".*(openapi|swagger).*\.ya?ml", _seen("API schema")),
    ("tasks", r"[Jj]ustfile|Taskfile\.ya?ml", _seen("tasks")),
    ("results", r"results\.json", _results),
    ("test results", r".*\.xml", _tests),
)


def _drawing(path: Path) -> bool:
    return path.suffix in DRAWINGS or (path.suffix in PICTURES and path.parent.name.lower() in {"diagram", "diagrams"})


def _folders(root: Path, files: list[Path]) -> dict[str, list[str]]:
    groups = {
        "decisions": [path for path in files if path.suffix == ".md" and path.parent.name.lower() in RECORDS],
        "diagrams": [path for path in files if _drawing(path)],
        "documents": [path for path in files if path.suffix in {".md", ".mdx"}],
    }
    out = {}
    for kind, paths in groups.items():
        folders = Counter(rel(root, path.parent) for path in paths)
        out[kind] = [f"{name}, {plural(number, 'file')}" for name, number in sorted(folders.items())]
    return out


def _project(root: Path, files: list[Path]) -> dict[str, list[str]]:
    name = repository(root)
    first = [path for path in files if path.parent == root and README.fullmatch(path.name)]
    lines = [f"{path.name}, {plural(len(read(path).splitlines()), 'line')}" for path in first]
    sub = "" if name.endswith(".github.io") else name
    return {"readme": lines, "repository": [f"{name}, sub-folder /{sub}"] if name else []}


def sources(root: Path) -> tuple[list[str], bool]:
    found: dict[str, list[str]] = {kind: [] for kind in KINDS}
    right, files = True, _files(root)
    for path in files:
        for of, pattern, reader in READERS:
            if not re.fullmatch(pattern, path.name):
                continue
            try:
                for kind, text in reader(read(path)):
                    found[kind].append(f"{rel(root, path)}, {text}")
            except (ValueError, AttributeError, TypeError):
                right = False
                found[of].append(f"{rel(root, path)}, found, cannot read")
    found.update(_folders(root, files))
    found.update(_project(root, files))
    lines = [f"{kind}: {item}" for kind in KINDS for item in found[kind] or ["none found"]]
    count, empty = sum(map(len, found.values())), sum(not items for items in found.values())
    lost = f"{plural(empty, 'kind')} with none"
    return [*lines, f"docs sources: {plural(count, 'source')}, {lost}"], bool(count) and right
