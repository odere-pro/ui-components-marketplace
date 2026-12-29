from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from ui_astro.files import Lines, Place, read, rel, tree
from ui_astro.imports import THEME, Import, components, of_page, of_script, of_style
from ui_astro.markup import Attribute, Page, Tag, page
from ui_astro.scan import without_comments

ASTRO_FILE = ".astro"
SCRIPTS = (".ts", ".js", ".mjs", ".tsx", ".jsx", ".mdx", ".svelte", ".vue")
STYLES = (".css",)
PRE_PAINT = re.compile(r"(?<!sideColumns\.)\bprePaint\b")
SIDE_PAINT = re.compile(r"\bsideColumns\.prePaint\b")
ENDPOINT = re.compile(r"(?:^|/)pages/.*\.js\.[jt]s$")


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
        if self.path.endswith(ASTRO_FILE):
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
        return next((tag for tag in self.page.tags if tag.name == "html"), None)

    def _written(self) -> list[str]:
        tags = [tag for tag in self.page.tags if tag.name in {"script", "Fragment"}]
        values = [(tag.name, item.value) for tag in tags for item in tag.attributes]
        return [value for name, value in values if name == "script" or "<script" in value]

    @property
    def pre_paint(self) -> bool:
        return any(PRE_PAINT.search(text) for text in self._written())

    @property
    def sends_mode(self) -> bool:
        return ENDPOINT.search(self.path) is not None and PRE_PAINT.search(without_comments(self.text)) is not None

    @property
    def side_paint(self) -> bool:
        if not self.path.endswith(ASTRO_FILE):
            return SIDE_PAINT.search(without_comments(self.text)) is not None
        values = self._written()
        return any(SIDE_PAINT.search(text) for text in (without_comments(self.text[slice(*self.page.front)]), *values))


def load(root: Path, suffixes: tuple[str, ...] = (ASTRO_FILE, *STYLES, *SCRIPTS)) -> list[File]:
    return [File(rel(root, path), read(path)) for path in tree(root, suffixes)]


def pages(files: list[File]) -> list[File]:
    return [file for file in files if file.path.endswith(ASTRO_FILE)]


def theme_imports(files: list[File]) -> list[Place]:
    return [file.place(item.offset) for file in files for item in file.imports if item.path == THEME]


def shown(tag: Tag, item: Attribute | None) -> str:
    if item is None:
        return "not readable" if tag.spread else "none"
    return f"{{{item.value}}}" if item.kind == "code" else f'"{item.value}"'
