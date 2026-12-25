from __future__ import annotations

from collections.abc import Iterable, Iterator

from ui_svelte.app import SVELTE_FILE, File
from ui_svelte.catalog import Catalog
from ui_svelte.markup import CODE, TEXT
from ui_svelte.rule import Finding, at

FILTER, TARGET = "FilterBar", "table"
TABLES = frozenset({"DataTable", "Table"})
SOURCES = (SVELTE_FILE, ".svx")


def _ids(files: Iterable[File]) -> set[str] | None:
    found = set()
    for file in files:
        for tag in file.page.tags:
            item = tag.get("id")
            if file.components.get(tag.name, tag.name) in TABLES and (tag.spread or (item and item.kind == CODE)):
                return None
            if item and item.kind == TEXT:
                found.add(item.value)
    return found


def filters(file: File, facts: Catalog, ids: set[str]) -> Iterator[Finding]:
    known = facts.get(FILTER)
    for tag, name in file.used():
        item = tag.get(TARGET)
        if name == FILTER and known and TARGET in known.props and item and item.kind == TEXT and item.value not in ids:
            message = f"has {TARGET} {item.value!r}, and no element of the app has that id: it stays hidden"
            yield at("SV-11", file, tag.offset, f"<{tag.name}> {message}")


def lost_filters(files: Iterable[File], app: list[File], facts: Catalog) -> list[Finding]:
    ids = _ids(app)
    pages = [file for file in files if file.path.endswith(SVELTE_FILE)]
    return [] if ids is None else [finding for file in pages for finding in filters(file, facts, ids)]
