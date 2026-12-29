from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from functools import cached_property
from html.parser import HTMLParser
from pathlib import Path

from ui_astro.files import BadInput, Place, rel

VOID = frozenset(["area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"])
DRAWING = frozenset({"svg", "math"})
SILENT = frozenset({"script", "style", "template"})
BLOCKS = "address article aside blockquote div dl fieldset figure footer form h1 h2 h3 h4 h5 h6 header hr main nav ol p"
ENDS = {
    **dict.fromkeys([*BLOCKS.split(), "pre", "section", "table", "ul"], frozenset({"p"})),
    **dict.fromkeys(["li"], frozenset({"p", "li"})),
    **dict.fromkeys(["dt", "dd"], frozenset({"p", "dt", "dd"})),
    **dict.fromkeys(["td", "th"], frozenset({"p", "td", "th"})),
    **dict.fromkeys(["tr", "tbody", "tfoot"], frozenset({"p", "td", "th", "tr"})),
}


@dataclass(eq=False)
class Node:
    tag: str
    attrs: dict[str, str]
    line: int
    parent: Node | None = None
    children: list[Node | str] = field(default_factory=list)

    def get(self, name: str) -> str:
        return self.attrs.get(name, "")

    def inside(self, tags: frozenset[str]) -> bool:
        node: Node | None = self
        while node:
            if node.tag in tags:
                return True
            node = node.parent
        return False

    def _parts(self, closed: frozenset[str] = frozenset()) -> Iterator[tuple[Node, Node | str]]:
        left: list[tuple[Node, Node | str]] = [(self, self)]
        while left:
            parent, part = left.pop()
            yield parent, part
            if isinstance(part, Node) and part.tag not in closed:
                left.extend((part, child) for child in reversed(part.children))

    def walk(self) -> Iterator[Node]:
        return (part for _, part in self._parts(frozenset({"template"})) if isinstance(part, Node))

    def raw(self) -> str:
        return "".join(part for _, part in self._parts() if isinstance(part, str))

    def chunks(self) -> Iterator[tuple[int, str]]:
        for parent, part in self._parts(SILENT):
            if isinstance(part, str) and part.strip():
                yield parent.line, " ".join(part.split())

    def text(self) -> str:
        return " ".join(text for _, text in self.chunks())


class _Reader(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = self.open = Node("", {}, 1)

    def _add(self, tag: str, attrs: list[tuple[str, str | None]]) -> Node:
        node = Node(tag, {name: value or "" for name, value in attrs}, self.getpos()[0], self.open)
        self.open.children.append(node)
        return node

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        while self.open.tag in ENDS.get(tag, frozenset()) and self.open.parent:
            self.open = self.open.parent
        node = self._add(tag, attrs)
        if tag not in VOID:
            self.open = node

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.open.inside(DRAWING) or tag in DRAWING:
            self._add(tag, attrs)
        else:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        node: Node | None = self.open
        while node and node.tag != tag:
            node = node.parent
        if node and node.parent:
            self.open = node.parent

    def handle_data(self, data: str) -> None:
        self.open.children.append(data)


@dataclass(frozen=True)
class Page:
    path: str
    text: str

    @cached_property
    def nodes(self) -> tuple[Node, ...]:
        reader = _Reader()
        reader.feed(self.text)
        reader.close()
        return tuple(reader.root.walk())

    @cached_property
    def ids(self) -> dict[str, Node]:
        return {node.get("id"): node for node in self.nodes if node.get("id")}

    @cached_property
    def redirect(self) -> bool:
        return any(node.get("http-equiv").lower() == "refresh" for node in self.tags("meta"))

    @cached_property
    def words(self) -> tuple[tuple[int, str], ...]:
        return tuple(self.nodes[0].chunks())

    def tags(self, *names: str) -> list[Node]:
        return [node for node in self.nodes if node.tag in names]

    def place(self, node: Node | None = None) -> Place:
        return Place(self.path, node.line if node else 1)


@dataclass(frozen=True)
class Site:
    root: Path
    base: str
    pages: tuple[Page, ...]

    @cached_property
    def files(self) -> frozenset[str]:
        return frozenset(rel(self.root, path) for path in self.root.rglob("*") if path.is_file())

    @cached_property
    def named(self) -> dict[str, Page]:
        return {page.path: page for page in self.pages}


def load(root: Path, base: str) -> Site:
    names = sorted(root.rglob("*.html"))
    if not names:
        raise BadInput(f"{root} has no .html file: build the site first")
    pages = tuple(Page(rel(root, path), path.read_text(encoding="utf-8", errors="replace")) for path in names)
    return Site(root, f"/{base.strip('/')}/".replace("//", "/"), pages)
