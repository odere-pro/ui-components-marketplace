from __future__ import annotations

import posixpath
import re
from collections.abc import Iterable, Iterator
from pathlib import Path

from ui_react.app import PAGES, STYLES, File, pages
from ui_react.catalog import Catalog, Component
from ui_react.css import Declaration, Sheet, sheet
from ui_react.inline import inline
from ui_react.markup import CODE, TEXT, Tag
from ui_react.rule import Finding, at

FILTER, TABLE, LIST = "FilterBar", "table", "list"
TABLES = frozenset({"DataTable", "Table"})
FIELDS = frozenset({"Field", "input"})
HIDDEN = "it stays hidden"
LOST = {TABLE: HIDDEN, LIST: HIDDEN, "searchField": "the search does nothing"}
GRID = frozenset({"grid", "inline-grid"})
COLUMNS = frozenset({"grid-template-columns", "grid-template", "grid"})
CLASS = re.compile(r"\.([\w-]+)")
MODULE = ".module.css"
GRID_FIX = "set grid-template-columns: minmax(0, 1fr)"


def _holds(file: File, tag: Tag, target: str) -> bool:
    if target == LIST:
        return not tag.component
    return file.components.get(tag.name, tag.name) in (TABLES if target == TABLE else FIELDS)


def _ids(files: Iterable[File]) -> tuple[set[str], set[str]]:
    found: set[str] = set()
    unknown: set[str] = set()
    for file in files:
        for tag in file.page.tags:
            item = tag.get("id")
            if tag.spread or (item and item.kind == CODE):
                unknown |= {target for target in LOST if _holds(file, tag, target)}
            if item and item.kind == TEXT:
                found.add(item.value)
    return found, unknown


def _targets(tag: Tag, known: Component) -> Iterator[str]:
    given = [target for target in (TABLE, LIST) if tag.get(target)]
    if LIST in known.props and len(given) != 1 and not tag.spread:
        yield f"has {' and '.join(given) or 'no table and no list'}, so the page stops with an error: give 1 of the 2"


def filters(file: File, facts: Catalog, ids: set[str], unknown: set[str]) -> Iterator[Finding]:
    known = facts.get(FILTER)
    for tag, name in file.used():
        if name != FILTER or known is None:
            continue
        for message in _targets(tag, known):
            yield at("RK-11", file, tag.offset, f"<{tag.name}> {message}")
        for target in (name for name in LOST if name in known.props and name not in unknown):
            item = tag.get(target)
            if item and item.kind == TEXT and item.value not in ids:
                message = f"has {target} {item.value!r}, and no element of the app has that id: {LOST[target]}"
                yield at("RK-11", file, tag.offset, f"<{tag.name}> {message}")


def lost_filters(files: Iterable[File], app: list[File], facts: Catalog) -> list[Finding]:
    ids, unknown = _ids(pages(app))
    chosen = [file for file in files if file.path.endswith(PAGES)]
    return [finding for file in chosen for finding in filters(file, facts, ids, unknown)]


def _inside(file: File, grid: Tag, tag: Tag) -> bool:
    depth = len(grid.parents)
    if tag.offset <= grid.offset or tag.root != grid.root or len(tag.parents) <= depth + 1:
        return False
    between = (other for other in file.page.tags if grid.offset < other.offset < tag.offset)
    return all(len(other.parents) > depth for other in between)


def _held(file: File, grid: Tag) -> str:
    wide = (tag for tag, name in file.used() if name in TABLES)
    return next((tag.name for tag in wide if _inside(file, grid, tag)), "")


def _columns(found: Sheet, selector: str, grid: Declaration) -> str | None:
    values = [
        item.value
        for item in found.declarations
        if item.name in COLUMNS
        and selector in item.scope.selectors
        and item.scope.conditions in ((), grid.scope.conditions)
    ]
    return values[-1].strip() if values else None


def _growing(found: Sheet) -> Iterator[tuple[str, int]]:
    for item in found.declarations:
        for selector in item.scope.selectors if item.name == "display" and item.value.strip() in GRID else ():
            name = CLASS.fullmatch(selector)
            if name and _columns(found, selector, item) in (None, "1fr"):
                yield name.group(1), item.offset


def _reads(page: File, style: File) -> bool:
    if not style.path.endswith(MODULE):
        return True
    here = Path(page.path).parent.as_posix()
    return any(posixpath.normpath(f"{here}/{item.path}") == style.path for item in page.imports)


def _message(grid: str, name: str) -> str:
    return f"the grid {grid} grows with <{name}>, so a phone scrolls the page sideways: {GRID_FIX}"


def _inline_grids(page: File) -> Iterator[Finding]:
    for tag in page.page.tags:
        text = inline(tag)
        grows = [True for _ in _growing(sheet(f".a {{ {text} }}"))] if text else []
        name = _held(page, tag) if grows else ""
        if name:
            yield at("RK-10", page, tag.offset, _message(f"<{tag.name}>", name))


def growing_grids(files: Iterable[File], app: list[File], _: Catalog) -> list[Finding]:
    chosen, out = {file.path for file in files}, []
    views = pages(app)
    for page in views:
        out += [item for item in _inline_grids(page) if page.path in chosen]
    for style in (file for file in app if file.path.endswith(STYLES)):
        for name, offset in _growing(sheet(style.text)):
            for page in views:
                if not chosen & {page.path, style.path} or not _reads(page, style):
                    continue
                held = (_held(page, tag) for tag in page.page.tags if name in tag.classes)
                found = next(filter(None, held), "")
                if found:
                    out.append(at("RK-10", style, offset, _message(f".{name} of {page.path}", found)))
    return out


RULES = (lost_filters, growing_grids)
