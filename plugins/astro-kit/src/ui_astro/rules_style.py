from __future__ import annotations

import re
from collections.abc import Iterator

from ui_astro.app import File
from ui_astro.catalog import Catalog
from ui_astro.colour_names import NAMES
from ui_astro.css import Declaration, Sheet, sheet
from ui_astro.markup import TEXT, Tag, only
from ui_astro.rule import Finding, at

COLOUR_CALL = r"\b(?:rgb|hsl)a?\(|\b(?:hwb|lab|lch|oklab|oklch|color)\("
COLOUR = re.compile(rf"#(?:[0-9a-f]{{8}}|[0-9a-f]{{6}}|[0-9a-f]{{3,4}})\b|{COLOUR_CALL}", re.I)
NAMED = re.compile(rf"(?<![\w-])(?:{'|'.join(NAMES)})(?![\w-])", re.I)
IGNORED = re.compile(r"""url\([^)]*\)|"[^"]*"|'[^']*'|var\(\s*--[\w-]+""")
COLOURED = re.compile(
    r"(?:.*-)?color|background(?:-image)?|border(?:-(?:\w+-)?\w+)?|outline|fill|stroke|(?:box|text)-shadow"
)
SIZED = re.compile(r"(?:padding|margin)(?:-[\w-]+)?|(?:row-|column-)?gap|font-size|border(?:-\w+-\w+)?-radius")
LENGTH = re.compile(r"(?<![\w.#-])-?(\d*\.?\d+)(px|rem)\b", re.I)
GRID = frozenset({"grid", "inline-grid"})
COLUMNS = frozenset({"grid-template-columns", "grid-template", "grid"})
WIDE = frozenset({"Table", "DataTable"})
CLASS = re.compile(r"\.([\w-]+)")
KINDS = (("font-size", "--ui-type-"), ("radius", "--ui-radius-"), ("", "--ui-space-"))
GRID_FIX = "set grid-template-columns: minmax(0, 1fr)"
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


def _styles(file: File) -> Iterator[tuple[int, Sheet]]:
    if file.path.endswith(".css"):
        yield 0, sheet(file.text)
        return
    spans = [tag.body for tag in file.page.blocks("style") if tag.get("lang") is None]
    if spans:
        yield 0, sheet(only(file.text, spans))
    for tag in file.page.tags:
        item = tag.get("style")
        if item and item.kind == TEXT:
            yield tag.offset, sheet(item.value)


def style_values(file: File, _: Catalog) -> Iterator[Finding]:
    for base, found in _styles(file):
        for item in found.declarations:
            if item.name.startswith("--") or _printed(item):
                continue
            offset = base or item.offset
            if colour := _colour(item):
                yield at("AK-02", file, offset, f"{item.name} has the colour {colour}: use a --ui-color- variable")
            if size := _size(item):
                variable = _variable(item.name)
                yield at("AK-03", file, offset, f"{item.name} has the size {size}: use a {variable} variable")


def library_selectors(file: File, facts: Catalog) -> Iterator[Finding]:
    for base, found in _styles(file):
        for selector, offset in found.selectors:
            name = facts.classes.search(selector)
            if name:
                yield at("AK-04", file, base or offset, f"a style for {name.group()}: change a --ui- variable instead")


def _wide(file: File) -> list[Tag]:
    return [tag for tag, name in file.used() if name in WIDE]


def _depth(tag: Tag) -> int:
    return len([name for name in tag.parents if name != "Fragment"])


def _inside(file: File, grid: Tag, tag: Tag) -> bool:
    if tag.offset <= grid.offset or _depth(tag) <= _depth(grid) + 1:
        return False
    between = (other for other in file.page.tags if grid.offset < other.offset < tag.offset)
    return all(len(other.parents) > len(grid.parents) for other in between)


def _holds(file: File, selector: str, wide: list[Tag]) -> str:
    name = CLASS.fullmatch(selector)
    if name is None:
        return ""
    for tag in file.page.tags:
        item = tag.get("class")
        if item and item.kind == TEXT and name.group(1) in item.value.split():
            found = next((inner for inner in wide if _inside(file, tag, inner)), None)
            if found:
                return found.name
    return ""


def _columns(found: Sheet, selector: str, grid: Declaration) -> str | None:
    values = [
        item.value
        for item in found.declarations
        if item.name in COLUMNS
        and selector in item.scope.selectors
        and item.scope.conditions in ((), grid.scope.conditions)
    ]
    return values[-1].strip() if values else None


def growing_grid(file: File, _: Catalog) -> Iterator[Finding]:
    wide = _wide(file)
    for base, found in _styles(file) if wide else ():
        for item in found.declarations:
            if item.name != "display" or item.value.strip() not in GRID:
                continue
            for selector in item.scope.selectors:
                name = _holds(file, selector, wide)
                if name and _columns(found, selector, item) in (None, "1fr"):
                    message = f"the grid {selector} grows with <{name}>, so a phone scrolls the page sideways"
                    yield at("AK-10", file, base or item.offset, f"{message}: {GRID_FIX}")


RULES = (style_values, library_selectors, growing_grid)
