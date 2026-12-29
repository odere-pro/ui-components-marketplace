from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from ui_react.document import document
from ui_react.files import Lines, Place, read, rel, tree
from ui_react.imports import THEME, Import, components, of_script, of_style
from ui_react.markup import CODE, Attribute, Page, Tag, page
from ui_react.scan import without_comments

PAGES = (".tsx", ".jsx")
SCRIPTS = (".ts", ".js", ".mts", ".mjs")
STYLES = (".css",)
DOCUMENT = "index.html"
RAW_HTML = "dangerouslySetInnerHTML"
PRE_PAINT = re.compile(r"(?<!sideColumns\.)\bprePaint\b")
SIDE_PAINT = re.compile(r"\bsideColumns\.prePaint\b")
SETS_MODE = re.compile(r"dataset\.mode|data-mode")
WRITES_PAGE = re.compile(r"\btransformIndexHtml\b|<script\b")
SERVER = "react-dom/server"
HYDRATES = re.compile(r"\bhydrateRoot\b")


@dataclass(frozen=True)
class File:
    path: str
    text: str

    @cached_property
    def page(self) -> Page:
        if self.path.endswith(DOCUMENT):
            return document(self.text)
        return page(self.text) if self.path.endswith(PAGES) else Page(self.text)

    @cached_property
    def lines(self) -> Lines:
        return Lines(self.text)

    @cached_property
    def code(self) -> str:
        return without_comments(self.text)

    @cached_property
    def imports(self) -> list[Import]:
        if self.path.endswith(DOCUMENT):
            return []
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
        return next((tag for tag in self.page.tags if tag.name == "html"), None)

    @property
    def entries(self) -> list[str]:
        if not self.path.endswith(DOCUMENT):
            return []
        found = [item.value for tag in self.page.tags if tag.name == "script" and (item := tag.get("src"))]
        return [value.lstrip("/") if value.startswith("/") else self._near(value) for value in found]

    def _near(self, value: str) -> str:
        return (Path(self.path).parent / value).as_posix()

    @property
    def server(self) -> bool:
        if self.path.endswith((DOCUMENT, *STYLES)):
            return False
        known = any(item.path.startswith(SERVER) for item in self.imports)
        return known or self.html is not None or HYDRATES.search(self.code) is not None

    @property
    def pre_paint(self) -> bool:
        if self.path.endswith(DOCUMENT):
            return any(SETS_MODE.search(self.text[slice(*tag.body)]) for tag in self.page.blocks("script"))
        if any(tag.name == "script" and tag.get(RAW_HTML) for tag in self.page.tags):
            return bool(PRE_PAINT.search(self.code) or SETS_MODE.search(self.code))
        return bool(WRITES_PAGE.search(self.code) and PRE_PAINT.search(self.code))

    @property
    def side_paint(self) -> bool:
        return SIDE_PAINT.search(self.code) is not None


def _own(path: str) -> bool:
    name = Path(path).name
    return not name.endswith(".html") or name == DOCUMENT


def load(root: Path, suffixes: tuple[str, ...] = (*PAGES, *STYLES, *SCRIPTS, DOCUMENT)) -> list[File]:
    paths = [(rel(root, path), path) for path in tree(root, suffixes)]
    return [File(name, read(path)) for name, path in paths if _own(name)]


def pages(files: list[File]) -> list[File]:
    return [file for file in files if file.path.endswith(PAGES)]


def theme_imports(files: list[File]) -> list[Place]:
    return [file.place(item.offset) for file in files for item in file.imports if item.path == THEME]


def shown(tag: Tag, item: Attribute | None) -> str:
    if item is None:
        return "not readable" if tag.spread else "none"
    return f"{{{item.value}}}" if item.kind == CODE else f'"{item.value}"'
