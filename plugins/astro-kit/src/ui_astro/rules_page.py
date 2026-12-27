from __future__ import annotations

import posixpath
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from pathlib import PurePosixPath

from ui_astro.app import ASTRO_FILE, File
from ui_astro.catalog import Catalog
from ui_astro.markup import Tag
from ui_astro.rule import Finding, at
from ui_astro.rules_markup import levels, with_seal

PAGES, SLOT = "pages", "slot"
ALIASES = ("@/", "~/")
SOURCE = "src/"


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


KINDS: tuple[tuple[str, str, Reader], ...] = (("AK-05", "h1", _headings), ("AK-07", "seal", _seals))


def _always(tag: Tag) -> bool:
    return tag.branch is None and SLOT not in tag.parents


def _target(file: File, path: str) -> str:
    alias = next((name for name in ALIASES if path.startswith(name)), "")
    if alias:
        return SOURCE + path.removeprefix(alias)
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


def _is_page(file: File) -> bool:
    folders = PurePosixPath(file.path).parts
    return file.path.endswith(ASTRO_FILE) and PAGES in folders[:-1] and not any(name[0] == "_" for name in folders)


def second_marks(files: Iterable[File], app: list[File], facts: Catalog) -> list[Finding]:
    total = _Sum({file.path: file for file in app if file.path.endswith(ASTRO_FILE)}, facts)
    out = []
    for file in filter(_is_page, files):
        for code, what, read in KINDS:
            found = list(total.marks(file, read, None, (file.path,)))
            out += [mark.after(found[0], code, what) for mark in found[1:]]
    return out
