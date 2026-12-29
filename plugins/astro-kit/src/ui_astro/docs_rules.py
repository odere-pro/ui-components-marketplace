from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterator

from ui_astro.docs_site import Node, Page, Site
from ui_astro.files import Lines, Place
from ui_astro.rule import Finding

SHELL = re.compile(r"(?:^|\s)language-(?:bash|sh|shell|zsh|console|shellsession)(?=\s|$)")
REPLACE = re.compile(r"<[A-Za-z][\w-]*(?: [\w-]+)*>|…|(?<!\S)\.\.\.(?!\S)")
HOST = re.compile(r"\s*(?:https?:)?//", re.I)
CSS_HOST = re.compile(r"(?:url\(\s*|@import\s+)[\"']?(?:https?:)?//", re.I)
LOADS = frozenset(
    {"stylesheet", "icon", "preload", "modulepreload", "manifest", "preconnect", "apple-touch-icon", "mask-icon"}
)
SOURCES = {
    "script": "src",
    "img": "src",
    "iframe": "src",
    "audio": "src",
    "video": "src",
    "source": "src",
    "embed": "src",
    "track": "src",
    "object": "data",
}
CODE = frozenset({"", "module", "text/javascript", "application/javascript"})
BOXES = frozenset({"", "region", "group"})
PLAIN = frozenset({"presentation", "none"})


def _head(page: Page) -> Iterator[Finding]:
    for tag in ("h1", "main"):
        count = len(page.tags(tag))
        if count != 1:
            yield Finding("LD-1", page.place(), f"the page has {count} {tag} elements, and it needs 1")
    if not any(node.raw().strip() for node in page.tags("title") if not node.inside(frozenset({"svg"}))):
        yield Finding("LD-1", page.place(), "the page has no title")
    if not any(node.get("name") == "description" and node.get("content").strip() for node in page.tags("meta")):
        yield Finding("LD-1", page.place(), "the page has no description")


def structure(page: Page) -> Iterator[Finding]:
    if page.redirect:
        return
    yield from _head(page)
    for name, count in Counter(node.get("id") for node in page.nodes if node.get("id")).items():
        if count > 1:
            yield Finding("LD-1", page.place(page.ids[name]), f'the page has the id "{name}" {count} times')


def _command(node: Node) -> bool:
    if node.get("data-part") == "command":
        return True
    if node.tag != "pre":
        return False
    names = [f"language-{part.get('data-language')} {part.get('class')}" for part in node.walk()]
    around = node.parent.walk() if node.parent and "data-ui-copy" in node.parent.attrs else ()
    names += [f"language-{part.text()}" for part in around if part.get("data-part") == "language"]
    return any(SHELL.search(name) for name in names)


def commands(page: Page) -> Iterator[Finding]:
    for node in filter(_command, page.nodes):
        hit = REPLACE.search(node.raw())
        if hit:
            yield Finding("LD-16", page.place(node), f'a command to copy has the part "{hit[0]}" to replace')


def _name(page: Page, node: Node) -> str:
    labels = [page.ids[name].raw() for name in node.get("aria-labelledby").split() if name in page.ids]
    captions = [part.raw() for part in node.walk() if part.tag == "caption"] if node.tag == "table" else []
    texts = (" ".join(labels), node.get("aria-label"), *captions[:1])
    return next((" ".join(text.split()) for text in texts if text.strip()), "")


def names(page: Page) -> Iterator[Finding]:
    tables = [node for node in page.tags("table") if node.get("role") not in PLAIN]
    boxes = [
        node
        for node in page.tags("pre", "div", "section", "figure")
        if node.get("tabindex") == "0" and node.get("role") in BOXES
    ]
    for kind, nodes in (("table", tables), ("scroll box", boxes)):
        seen: set[str] = set()
        for node in nodes:
            name = _name(page, node)
            if not name:
                yield Finding("LD-18", page.place(node), f"a {kind} has no name")
            elif name in seen:
                yield Finding("LD-18", page.place(node), f'a second {kind} has the name "{name}"')
            seen.add(name)


def _addresses(node: Node) -> list[str]:
    if node.tag == "link":
        return [node.get("href")] if LOADS & set(node.get("rel").lower().split()) else []
    if node.tag not in SOURCES:
        return []
    parts = [part.strip().split(" ")[0] for part in node.get("srcset").split(",")]
    return [node.get(SOURCES[node.tag]), node.get("poster"), *parts]


def _inline(page: Page) -> Iterator[Finding]:
    groups = {
        "a script in the page": [
            node for node in page.tags("script") if not node.get("src") and node.get("type").lower() in CODE
        ],
        "a style element": page.tags("style"),
        "a style attribute": [node for node in page.nodes if node.get("style")],
        "an event attribute": [node for node in page.nodes if any(name.startswith("on") for name in node.attrs)],
    }
    for what, nodes in groups.items():
        if nodes:
            count = "1 element has" if len(nodes) == 1 else f"{len(nodes)} elements have"
            yield Finding("LD-33", page.place(nodes[0]), f"{count} {what}, and a strict policy refuses it")


def policy(page: Page) -> Iterator[Finding]:
    for node in page.nodes:
        for address in _addresses(node):
            if HOST.match(address):
                yield Finding("LD-33", page.place(node), f"the page loads {address.strip()} from another host")
    yield from _inline(page)


def styles(site: Site) -> Iterator[Finding]:
    for path in sorted(site.root.rglob("*.css")):
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = Lines(text)
        for hit in CSS_HOST.finditer(text):
            place = Place(path.relative_to(site.root).as_posix(), lines.line(hit.start()))
            yield Finding("LD-33", place, "the style loads a file from another host")


RULES = (structure, commands, names, policy)
