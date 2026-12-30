from __future__ import annotations

import os
import re
from collections.abc import Iterator
from pathlib import Path

from ui_docs.files import Lines, Place, read, rel
from ui_docs.rule import Finding

SKIP = frozenset(["node_modules", "dist", "build", "coverage", "public", "static"])
PAGES = frozenset([".astro", ".svelte", ".vue", ".html"])
BLOCK = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S | re.I)
COMMENT = re.compile(r"/\*.*?\*/", re.S)
RULE = re.compile(r"(?:^|[{};])([^{};@]*\.ui-[a-z][^{};]*)\{")
PAIR = re.compile(r"(?:^|[{;\s])(-{0,2}[a-zA-Z][\w-]*)\s*:\s*([^;{}]+)(?=[;}])")
COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(")
SIZE = re.compile(r"^\s*(\d*\.?\d+(?:px|pt|rem|em|%))\b")


def _blank(hit: re.Match[str]) -> str:
    return re.sub(r"[^\n]", " ", hit[0])


def _styles(path: Path) -> Iterator[tuple[int, str]]:
    text = read(path)
    if path.suffix == ".css":
        yield 0, text
        return
    for hit in BLOCK.finditer(text):
        yield hit.start(1), hit[1]


def _faults(text: str) -> Iterator[tuple[int, str]]:
    for hit in RULE.finditer(text):
        name = " ".join(hit[1].split())
        yield hit.start(1) + len(hit[1]) - len(hit[1].lstrip()), f"the selector {name} changes a part of the kit"
    for hit in PAIR.finditer(text):
        name, value = hit[1].lower(), hit[2]
        colour = None if name.startswith("--ui-") else COLOUR.search(value)
        size = SIZE.match(value) if name == "font-size" else None
        if colour:
            yield hit.start(2) + colour.start(), f"the colour {colour[0]} is fixed: use a --ui- variable"
        if size:
            yield hit.start(2), f"the font size {size[1]} is fixed: use a --ui- variable"


def files(root: Path) -> list[Path]:
    out: list[Path] = []
    for here, names, found in os.walk(root):
        names[:] = [name for name in names if name not in SKIP and not name.startswith(".")]
        out.extend(Path(here) / name for name in found if Path(name).suffix in {".css", *PAGES})
    return sorted(out)


def check(root: Path) -> Iterator[Finding]:
    for path in files(root):
        lines = Lines(read(path))
        for start, text in _styles(path):
            for at, message in _faults(COMMENT.sub(_blank, text)):
                yield Finding("SH-13", Place(rel(root, path), lines.line(start + at)), message)
