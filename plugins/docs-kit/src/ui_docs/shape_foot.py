from __future__ import annotations

from collections.abc import Iterator
from itertools import groupby

from ui_docs.rule import Finding
from ui_docs.shape import OUTSIDE, Shell, kit, mode, under
from ui_docs.site import Node
from ui_docs.spec_file import Spec

ORDER = ("list", "progress", "link", "mode")
NEEDED = (("progress", "ProgressBar"), ("link", "outside link"), ("mode", "mode control"))
UNSEEN = "ui-visually-hidden"
QUIET = frozenset({"script", "template"})


def _kind(node: Node) -> str:
    if kit(node, "ui-part-nav"):
        return "list"
    if kit(node, "ui-progress-bar"):
        return "progress"
    if node.tag == "a" and node.get("href").startswith(OUTSIDE):
        return "link"
    return "mode" if mode(node) else ""


def marks(left: Node) -> list[tuple[str, Node]]:
    out: list[tuple[str, Node]] = []
    for node in left.walk():
        name = _kind(node)
        inside = name == "mode" and any(kind == "mode" and under(node, top) for kind, top in out)
        if name and not inside:
            out.append((name, node))
    return out


def _box(nodes: list[Node]) -> Node | None:
    box = nodes[0].parent
    while box is not None and not all(under(node, box) for node in nodes):
        box = box.parent
    return box


def _place(shell: Shell, left: Node, found: list[tuple[str, Node]]) -> Iterator[Finding]:
    foot = [node for name, node in found if name != "list"]
    if len(foot) < 2:
        return
    box = _box(foot)
    if box is None or box is left or any(under(node, box) for name, node in found if name == "list"):
        text = "the progress, the links and the mode have no box of their own at the end of the left column"
        yield shell.finding("SH-09", foot[0], text)
        return
    last = [node for node in left.walk() if node.tag not in QUIET][-1]
    if not under(last, box):
        yield shell.finding("SH-09", last, "an element is after the foot of the left column, and the foot is last")


def _shown(node: Node) -> str:
    parts = []
    for child in node.children:
        if isinstance(child, str):
            parts.append(child)
        elif child.tag != "svg" and not kit(child, UNSEEN) and "hidden" not in child.attrs:
            parts.append(_shown(child))
    return " ".join(" ".join(parts).split())


def _mode(shell: Shell, found: list[tuple[str, Node]]) -> Iterator[Finding]:
    top = next((node for name, node in found if name == "mode"), None)
    if top is None:
        return
    button = next((node for node in top.walk() if node.tag == "button"), top)
    shown = _shown(button)
    if shown:
        text = f'the mode control shows the text "{shown}": show an icon only, and keep the text as the name'
        yield shell.finding("SH-09", top, f"{text} for a screen reader")
    elif not (button.get("aria-label") or button.text()).strip():
        yield shell.finding("SH-09", top, "the mode control has no name for a screen reader")


def left_foot(shell: Shell, spec: Spec) -> Iterator[Finding]:
    left = shell.left
    if left is None:
        return
    found = marks(left)
    names = [name for name, _ in found]
    if spec.name.casefold() not in left.text().casefold():
        yield shell.finding("SH-09", left, f'the left column does not show the name of the site "{spec.name}"')
    links = {node.get("href").rstrip("/") for name, node in found if name == "link"}
    for link in spec.links:
        if link.href.rstrip("/") not in links:
            yield shell.finding("SH-09", left, f"the left column has no link to {link.href} of the spec")
    for name, text in NEEDED:
        if name not in names:
            yield shell.finding("SH-09", left, f"the left column has no {text}")
    if names != sorted(names, key=ORDER.index):
        shown = ", ".join(name for name, _ in groupby(names))
        text = f"the left column has the order {shown}, and it needs the part list, the progress, the links, the mode"
        yield shell.finding("SH-09", found[0][1], text)
    yield from _mode(shell, found)
    yield from _place(shell, left, found)
