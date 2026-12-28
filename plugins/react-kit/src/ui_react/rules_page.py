from __future__ import annotations

import posixpath
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass

from ui_react.app import File, pages
from ui_react.catalog import Catalog
from ui_react.markup import Tag
from ui_react.rule import Finding, at
from ui_react.rules_markup import levels, with_seal

ALIASES = ("@/", "~/")
SOURCE = "src/"
ENDINGS = ("", ".tsx", ".jsx", "/index.tsx", "/index.jsx")
Reader = Callable[[File, Catalog], list[Tag]]


@dataclass(frozen=True)
class Mark:
    file: File
    tag: Tag
    use: Tag

    @property
    def place(self) -> str:
        return self.file.place(self.tag.offset).text()

    def after(self, first: Mark, what: str) -> str:
        source = "" if self.use is self.tag else f" from {self.place}"
        return f"<{self.use.name}> gives a second {what}{source}: {first.place} has the first"


def _headings(file: File, facts: Catalog) -> list[Tag]:
    return [tag for tag, level in levels(file, facts) if level == 1 and not tag.conditional]


def _seals(file: File, facts: Catalog) -> list[Tag]:
    return list(with_seal(file, facts))


KINDS: tuple[tuple[str, str, Reader], ...] = (("RK-05", "h1", _headings), ("RK-07", "seal", _seals))


def _target(file: File, path: str) -> str:
    alias = next((name for name in ALIASES if path.startswith(name)), "")
    if alias:
        return SOURCE + path.removeprefix(alias)
    return posixpath.normpath(posixpath.join(posixpath.dirname(file.path), path)) if path.startswith(".") else ""


def _parts(file: File, views: dict[str, File]) -> dict[str, File]:
    out = {}
    for item in file.imports:
        target = _target(file, item.path)
        part = next((views[target + ending] for ending in ENDINGS if target + ending in views), None)
        if part and item.default and len({tag.root for tag in part.page.tags}) == 1:
            out[item.default] = part
    return out


class _Views:
    def __init__(self, views: dict[str, File], facts: Catalog) -> None:
        self.views, self.facts = views, facts

    def marks(self, file: File, root: int, read: Reader, seen: tuple[str, ...]) -> Iterator[Mark]:
        own = next((tag for tag in read(file, self.facts) if tag.root == root), None)
        parts = _parts(file, self.views)
        for tag in file.page.tags:
            if tag is own:
                yield Mark(file, tag, tag)
            part = parts.get(tag.name)
            if part and tag.root == root and not tag.conditional and part.path not in seen:
                inner = next(self.marks(part, part.page.tags[0].root, read, (*seen, part.path)), None)
                if inner:
                    yield Mark(inner.file, inner.tag, tag)


def second_marks(files: Iterable[File], app: list[File], facts: Catalog) -> list[Finding]:
    views = _Views({file.path: file for file in pages(app)}, facts)
    out = []
    for file in pages(list(files)):
        for root in sorted({tag.root for tag in file.page.tags}):
            for code, what, read in KINDS:
                found = list(views.marks(file, root, read, (file.path,)))
                out += [at(code, file, mark.use.offset, mark.after(found[0], what)) for mark in found[1:]]
    return out


RULES = (second_marks,)
