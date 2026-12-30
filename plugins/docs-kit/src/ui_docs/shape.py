from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cached_property

from ui_docs.rule import Finding
from ui_docs.site import Node, Page

HOME = "index.html"
OUTSIDE = ("http://", "https://")
MODE = re.compile(r"\bmode$", re.I)


def kit(node: Node, name: str) -> bool:
    return name in node.get("class").split()


def under(node: Node, top: Node | None) -> bool:
    here: Node | None = node
    while here is not None:
        if here is top:
            return True
        here = here.parent
    return False


def number(node: Node) -> str:
    return next((part.text() for part in node.walk() if part.get("data-part") == "number"), "")


def heading(part: Node) -> str:
    head = next((node for node in part.walk() if node.tag in {"h1", "h2", "h3"}), None)
    return head.text().removeprefix(number(head)).strip() if head else ""


def mode(node: Node) -> bool:
    if kit(node, "ui-mode-switch") or "data-ui-mode" in node.attrs:
        return True
    return node.tag == "button" and bool(MODE.search(node.get("aria-label") or node.text()))


@dataclass(frozen=True)
class Entry:
    number: str
    href: str
    label: str
    node: Node


@dataclass(frozen=True)
class Shell:
    page: Page

    def all(self, tag: str, name: str) -> list[Node]:
        return [node for node in self.page.tags(tag) if kit(node, name)]

    def _column(self, slot: str) -> Node | None:
        return next((node for node in self.page.tags("aside") if node.get("data-slot") == slot), None)

    @cached_property
    def frame(self) -> Node | None:
        return next(iter(self.all("div", "ui-frame")), None)

    @cached_property
    def left(self) -> Node | None:
        return self._column("left")

    @cached_property
    def right(self) -> Node | None:
        return self._column("right")

    @cached_property
    def main(self) -> Node | None:
        return next(iter(self.page.tags("main")), None)

    @cached_property
    def title(self) -> Node | None:
        return next(iter(self.all("header", "ui-page-title")), None)

    @cached_property
    def lists(self) -> list[list[Entry]]:
        return [entries(nav, "data-part-link") for nav in self.all("nav", "ui-part-nav")]

    @cached_property
    def parts(self) -> list[Node]:
        return [node for node in self.all("section", "ui-part") if "data-part" in node.attrs]

    @cached_property
    def tocs(self) -> list[Node]:
        return [node for node in self.all("nav", "ui-toc") if "data-toc" in node.attrs]

    @cached_property
    def order(self) -> dict[int, int]:
        return {id(node): at for at, node in enumerate(self.page.nodes)}

    def finding(self, code: str, node: Node | None, text: str) -> Finding:
        return Finding(code, self.page.place(node), text)

    def part(self, name: str) -> Node | None:
        return next((node for node in self.parts if node.get("data-part") == name), None)


def entries(nav: Node, mark: str = "") -> list[Entry]:
    out = []
    for item in nav.walk():
        if item.tag != "li" or (mark and mark not in item.attrs):
            continue
        link = next((node for node in item.walk() if node.tag == "a"), None)
        if link is not None:
            out.append(Entry(item.get(mark) if mark else "", link.get("href"), link.text(), link))
    return out
