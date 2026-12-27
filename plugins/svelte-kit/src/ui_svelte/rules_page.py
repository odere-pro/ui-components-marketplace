from __future__ import annotations

import posixpath
import re
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from pathlib import PurePosixPath

from ui_svelte.app import SVELTE_FILE, File
from ui_svelte.catalog import Catalog
from ui_svelte.markup import Tag
from ui_svelte.rule import Finding, at
from ui_svelte.rules_markup import levels, with_seal

ROUTES, SLOT = "routes", "slot"
ALIAS, LIBRARY = "$lib/", "src/lib/"
ROUTE_FILE = re.compile(r"\+(page|layout)(?:@([^/]*))?\.svelte")


@dataclass(frozen=True)
class Mark:
    file: File
    tag: Tag
    user: File
    use: Tag

    @property
    def place(self) -> str:
        return self.file.place(self.tag.offset).text()

    def after(self, first: Mark, code: str, what: str) -> Finding:
        source = "" if self.use is self.tag else f" from {self.place}"
        message = f"<{self.use.name}> gives a second {what}{source}: {first.place} has the first"
        return at(code, self.user, self.use.offset, message)


Reader = Callable[[File, Catalog], list[Tag]]


def _headings(file: File, facts: Catalog) -> list[Tag]:
    return [tag for tag, level in levels(file, facts) if level == 1]


def _seals(file: File, facts: Catalog) -> list[Tag]:
    return list(with_seal(file, facts))


KINDS: tuple[tuple[str, str, Reader], ...] = (("SV-05", "h1", _headings), ("SV-07", "seal", _seals))


def _always(tag: Tag) -> bool:
    return tag.branch is None and SLOT not in tag.parents


def _target(file: File, path: str) -> str:
    if path.startswith(ALIAS):
        return LIBRARY + path.removeprefix(ALIAS)
    return posixpath.normpath(posixpath.join(posixpath.dirname(file.path), path)) if path.startswith(".") else ""


def _parts(file: File, app: dict[str, File]) -> dict[str, File]:
    found = ((item.default, app.get(_target(file, item.path))) for item in file.imports)
    return {name: part for name, part in found if name and part}


class _Sum:
    def __init__(self, app: dict[str, File], facts: Catalog) -> None:
        self.app, self.facts = app, facts

    def marks(self, file: File, read: Reader, use: tuple[File, Tag] | None, seen: tuple[str, ...]) -> Iterator[Mark]:
        own = next((tag for tag in read(file, self.facts) if _always(tag)), None)
        parts = _parts(file, self.app)
        for tag in file.page.tags:
            user, shown = use or (file, tag)
            if tag is own:
                yield Mark(file, tag, user, shown)
            part = parts.get(tag.name)
            if part and _always(tag) and part.path not in seen:
                yield from self.marks(part, read, (user, shown), (*seen, part.path))


def _route(path: str, kind: str) -> re.Match[str] | None:
    found = ROUTE_FILE.fullmatch(posixpath.basename(path))
    return found if found and found.group(1) == kind and ROUTES in PurePosixPath(path).parts[:-1] else None


def _layouts(page: File, app: dict[str, File]) -> list[File]:
    layouts = {posixpath.dirname(path): file for path, file in app.items() if _route(path, "layout")}
    found = _route(page.path, "page")
    wanted = found.group(2) if found else None
    out: list[File] = []
    for folder in (path.as_posix() for path in PurePosixPath(page.path).parents):
        root = posixpath.basename(folder) == ROUTES
        name = "" if root else posixpath.basename(folder)
        layout = layouts.get(folder)
        if wanted in (None, name) and layout:
            out.insert(0, layout)
            reset = _route(layout.path, "layout")
            wanted = reset.group(2) if reset else None
        elif wanted == name:
            wanted = None
        if root:
            break
    return out


def second_marks(files: Iterable[File], app: list[File], facts: Catalog) -> list[Finding]:
    known = {file.path: file for file in app if file.path.endswith(SVELTE_FILE)}
    total = _Sum(known, facts)
    out = []
    for page in (file for file in files if _route(file.path, "page")):
        for code, what, read in KINDS:
            roots = [*_layouts(page, known), page]
            found = [mark for root in roots for mark in total.marks(root, read, None, (root.path,))]
            out += [mark.after(found[0], code, what) for mark in found[1:]]
    return out
