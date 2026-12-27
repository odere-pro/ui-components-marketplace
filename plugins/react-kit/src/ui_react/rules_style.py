from __future__ import annotations

import re
from collections.abc import Iterator

from ui_react.app import File
from ui_react.catalog import Catalog
from ui_react.colour_names import NAMES
from ui_react.css import Declaration, Sheet, sheet
from ui_react.inline import inline
from ui_react.markup import only
from ui_react.rule import Finding, at

COLOUR_CALL = r"\b(?:rgb|hsl)a?\(|\b(?:hwb|lab|lch|oklab|oklch|color)\("
COLOUR = re.compile(rf"#(?:[0-9a-f]{{8}}|[0-9a-f]{{6}}|[0-9a-f]{{3,4}})\b|{COLOUR_CALL}", re.I)
NAMED = re.compile(rf"(?<![\w-])(?:{'|'.join(NAMES)})(?![\w-])", re.I)
IGNORED = re.compile(r"""url\([^)]*\)|"[^"]*"|'[^']*'|var\(\s*--[\w-]+""")
COLOURED = re.compile(
    r"(?:.*-)?color|background(?:-image)?|border(?:-(?:\w+-)?\w+)?|outline|fill|stroke|(?:box|text)-shadow"
)
SIZED = re.compile(r"(?:padding|margin)(?:-[\w-]+)?|(?:row-|column-)?gap|font-size|border(?:-\w+-\w+)?-radius")
LENGTH = re.compile(r"(?<![\w.#-])-?(\d*\.?\d+)(px|rem)\b", re.I)
KINDS = (("font-size", "--ui-type-"), ("radius", "--ui-radius-"), ("", "--ui-space-"))
LEAST_PX = 3
REM_PX = 16


def _printed(item: Declaration) -> bool:
    return any(kind == "media" and re.match(r"print\b", text, re.I) for kind, text in item.scope.conditions)


def _colour(item: Declaration) -> str:
    value = IGNORED.sub(" ", item.value)
    found = COLOUR.search(value) or (NAMED.search(value) if COLOURED.fullmatch(item.name) else None)
    return found.group().rstrip("(") if found else ""


def _size(item: Declaration) -> str:
    if not SIZED.fullmatch(item.name):
        return ""
    for found in LENGTH.finditer(IGNORED.sub(" ", item.value)):
        size = float(found.group(1)) * (REM_PX if found.group(2).lower() == "rem" else 1)
        if size >= LEAST_PX:
            return found.group()
    return ""


def _variable(name: str) -> str:
    return next(prefix for part, prefix in KINDS if part in name)


def styles(file: File) -> Iterator[tuple[int, Sheet]]:
    if file.path.endswith(".css"):
        yield 0, sheet(file.text)
        return
    spans = [tag.body for tag in file.page.blocks("style")]
    if spans:
        yield 0, sheet(only(file.text, spans))
    for tag in file.page.tags:
        text = inline(tag)
        if text:
            yield tag.offset, sheet(text)


def style_values(file: File, _: Catalog) -> Iterator[Finding]:
    for base, found in styles(file):
        for item in found.declarations:
            if item.name.startswith("--") or _printed(item):
                continue
            offset = base or item.offset
            if colour := _colour(item):
                yield at("RK-02", file, offset, f"{item.name} has the colour {colour}: use a --ui-color- variable")
            if size := _size(item):
                variable = _variable(item.name)
                yield at("RK-03", file, offset, f"{item.name} has the size {size}: use a {variable} variable")


def library_selectors(file: File, facts: Catalog) -> Iterator[Finding]:
    for base, found in styles(file):
        for selector, offset in found.selectors:
            name = facts.classes.search(selector)
            if name:
                yield at("RK-04", file, base or offset, f"a style for {name.group()}: change a --ui- variable instead")


RULES = (style_values, library_selectors)
