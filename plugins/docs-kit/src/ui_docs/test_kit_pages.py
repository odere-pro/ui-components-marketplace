from __future__ import annotations

from pathlib import Path

import pytest

from ui_docs.site import Node, Page

pytestmark = pytest.mark.req("DK-05")

LIBRARIES = ("astro", "react", "svelte")
KEYS = ("data-part", "data-slot", "data-toc", "data-part-link", "data-variant", "data-section")
Mark = tuple[str, str, str, str]


def _page(fixtures: Path, library: str, name: str = "index.html") -> Page:
    return Page(name, (fixtures / "kit-pages" / library / name).read_text(encoding="utf-8"))


def _mark(node: Node) -> Mark | None:
    kit = [name for name in node.get("class").split() if name.startswith("ui-")]
    marks = sorted(name for name in node.attrs if name.startswith("data-ui-"))
    keys = [f"{key}={node.get(key)}" for key in KEYS if key in node.attrs]
    return (node.tag, " ".join(kit), " ".join(marks), " ".join(keys)) if kit or marks or keys else None


def _marks(page: Page) -> list[Mark]:
    return [mark for mark in map(_mark, page.nodes) if mark]


def _count(page: Page, tag: str, name: str) -> int:
    return sum(node.tag == tag and name in node.get("class").split() for node in page.nodes)


@pytest.mark.parametrize("name", ["index.html", "document.html"])
def test_the_3_libraries_draw_the_same_marks_in_the_same_order(fixtures: Path, name: str) -> None:
    astro, react, svelte = (_marks(_page(fixtures, library, name)) for library in LIBRARIES)
    assert len(astro) > 100
    assert react == astro
    assert svelte == astro


@pytest.mark.parametrize("library", LIBRARIES)
def test_the_home_page_of_the_kit_has_each_part_of_the_shell(fixtures: Path, library: str) -> None:
    page = _page(fixtures, library)
    frame = next(node for node in page.nodes if "ui-frame" in node.get("class").split())
    assert {"data-ui-side-controls", "data-ui-right-wide-only"} <= set(frame.attrs)
    assert [node.get("data-slot") for node in page.tags("aside")] == ["left", "right"]
    assert [node.get("data-part") for node in page.tags("section") if node.get("class") == "ui-part"] == list("123456")
    assert [node.get("data-toc") for node in page.tags("nav") if "ui-toc" in node.get("class")] == list("123456")
    assert [node.get("data-part-link") for node in page.tags("li") if node.get("data-part-link")] == list("123456") * 2
    counts = {
        ("header", "ui-page-title"): 1,
        ("div", "ui-progress-bar"): 1,
        ("span", "ui-mode-switch"): 1,
        ("details", "ui-part-menu"): 6,
        ("nav", "ui-part-end"): 6,
        ("footer", "ui-page-foot"): 1,
        ("code", "ui-inline-command"): 13,
        ("div", "ui-copy-button"): 6,
    }
    assert {key: _count(page, *key) for key in counts} == counts
    assert len(page.tags("h1")) == 1
    assert len([node for node in page.tags("tr") if node.get("data-part") == "detail-row"]) > 0
