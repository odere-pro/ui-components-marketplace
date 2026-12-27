from __future__ import annotations

from collections.abc import Iterable, Iterator

from ui_svelte.app import SVELTE_FILE, File
from ui_svelte.catalog import Catalog, Component
from ui_svelte.markup import CODE, TEXT, Tag
from ui_svelte.rule import Finding, at

FILTER, TABLE, LIST = "FilterBar", "table", "list"
TABLES = frozenset({"DataTable", "Table"})
FIELDS = frozenset({"Field", "input"})
HIDDEN = "it stays hidden"
LOST = {TABLE: HIDDEN, LIST: HIDDEN, "searchField": "the search does nothing"}
SOURCES = (SVELTE_FILE, ".svx")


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
            yield at("SV-11", file, tag.offset, f"<{tag.name}> {message}")
        for target in (name for name in LOST if name in known.props and name not in unknown):
            item = tag.get(target)
            if item and item.kind == TEXT and item.value not in ids:
                message = f"has {target} {item.value!r}, and no element of the app has that id: {LOST[target]}"
                yield at("SV-11", file, tag.offset, f"<{tag.name}> {message}")


def lost_filters(files: Iterable[File], app: list[File], facts: Catalog) -> list[Finding]:
    ids, unknown = _ids(app)
    pages = [file for file in files if file.path.endswith(SVELTE_FILE)]
    return [finding for file in pages for finding in filters(file, facts, ids, unknown)]
