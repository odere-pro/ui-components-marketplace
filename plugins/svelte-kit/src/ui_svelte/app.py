from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from ui_svelte.files import Lines, Place, read, rel, tree
from ui_svelte.imports import THEME, Import, components, of_page, of_script, of_style
from ui_svelte.markup import Attribute, Page, Tag, page
from ui_svelte.scan import without_comments

SVELTE_FILE = ".svelte"
SCRIPTS = (".ts", ".js", ".mjs", ".svx")
STYLES = (".css",)
DOCUMENTS = ("app.html", "index.html")
STATIC = "static"
HEAD = "svelte:head"
PRE_PAINT = re.compile(r"(?<!sideColumns\.)\bprePaint\b")
SIDE_PAINT = re.compile(r"\bsideColumns\.prePaint\b")
SETS_MODE = re.compile(r"dataset\.mode|data-mode")
CHANGES_PAGE = "transformPageChunk"


@dataclass(frozen=True)
class File:
    path: str
    text: str

    @cached_property
    def page(self) -> Page:
        return page(self.text)

    @cached_property
    def lines(self) -> Lines:
        return Lines(self.text)

    @cached_property
    def imports(self) -> list[Import]:
        if self.path.endswith((SVELTE_FILE, *DOCUMENTS)):
            return of_page(self.page)
        return of_style(self.text) if self.path.endswith(STYLES) else of_script(self.text)

    @cached_property
    def components(self) -> dict[str, str]:
        return components(self.imports)

    def place(self, offset: int) -> Place:
        return Place(self.path, self.lines.line(offset))

    def used(self) -> list[tuple[Tag, str]]:
        return [(tag, self.components[tag.name]) for tag in self.page.tags if tag.name in self.components]

    @property
    def html(self) -> Tag | None:
        if not self.path.endswith(DOCUMENTS):
            return None
        return next((tag for tag in self.page.tags if tag.name == "html"), None)

    def _scripts(self) -> list[str]:
        return [without_comments(self.text[slice(*tag.body)]) for tag in self.page.blocks("script")]

    @property
    def pre_paint(self) -> bool:
        if self.path.endswith(DOCUMENTS):
            return any(SETS_MODE.search(text) for text in self._scripts())
        if self.path.endswith(SVELTE_FILE):
            written = [item for item in self.page.code if item.text.startswith("@html") and HEAD in item.parents]
            texts = [*self._scripts(), *(item.text for item in written)]
            return bool(written) and any(PRE_PAINT.search(text) for text in texts)
        code = without_comments(self.text) if CHANGES_PAGE in self.text else ""
        return PRE_PAINT.search(code) is not None

    @property
    def side_paint(self) -> bool:
        if not self.path.endswith((SVELTE_FILE, *DOCUMENTS)):
            return SIDE_PAINT.search(without_comments(self.text)) is not None
        return any(SIDE_PAINT.search(text) for text in (*self._scripts(), *(item.text for item in self.page.code)))


def _own(path: str) -> bool:
    name = Path(path).name
    return STATIC not in Path(path).parts[:-1] and (not name.endswith(".html") or name in DOCUMENTS)


def load(root: Path, suffixes: tuple[str, ...] = (SVELTE_FILE, *STYLES, *SCRIPTS, *DOCUMENTS)) -> list[File]:
    paths = [(rel(root, path), path) for path in tree(root, suffixes)]
    return [File(name, read(path)) for name, path in paths if _own(name)]


def pages(files: list[File]) -> list[File]:
    return [file for file in files if file.path.endswith(SVELTE_FILE)]


def theme_imports(files: list[File]) -> list[Place]:
    return [file.place(item.offset) for file in files for item in file.imports if item.path == THEME]


def shown(tag: Tag, item: Attribute | None) -> str:
    if item is None:
        return "not readable" if tag.spread else "none"
    return f"{{{item.value}}}" if item.kind == "code" else f'"{item.value}"'
