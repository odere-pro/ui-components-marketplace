from __future__ import annotations

import pytest

from ui_svelte import audit
from ui_svelte.app import load
from ui_svelte.catalog import catalog
from ui_svelte.conftest import Write
from ui_svelte.rules_page import second_marks

pytestmark = pytest.mark.req("AS-02")

Capture = pytest.CaptureFixture[str]
KIT = "import Button from '@odere-pro/ui-components-kit-svelte/Button.svelte';\n"
KIT += "import PageTitle from '@odere-pro/ui-components-kit-svelte/PageTitle.svelte';\n"
ROUTES = "src/routes"
PAGE, LAYOUT, PANEL = f"{ROUTES}/a/+page.svelte", f"{ROUTES}/+layout.svelte", "src/lib/Panel.svelte"
REST = "{@render children()}"
SEAL = '<Button label="a" seal />'


def _file(body: str, *imports: str) -> str:
    lines = "".join(f"import {name.split('/')[-1].split('.')[0]} from '{name}';\n" for name in imports)
    return f"<script>\n{KIT}{lines}</script>\n{body}"


def _marks(root: object, capsys: Capture, *args: str) -> list[str]:
    audit.main(["--root", str(root), *args])
    return [line for line in capsys.readouterr().out.splitlines() if line.startswith(("SV-05", "SV-07"))]


def test_an_h1_in_the_layout_and_in_the_page_is_a_fault_of_the_page(app: Write, capsys: Capture) -> None:
    root = app({PAGE: _file("<h1>a</h1>"), LAYOUT: _file(f"<h1>b</h1>{REST}")})
    wanted = [f"SV-05 {PAGE}:5 <h1> gives a second h1: {LAYOUT}:5 has the first"]
    assert _marks(root, capsys) == wanted
    assert _marks(root, capsys, "--file", PAGE) == wanted
    assert _marks(root, capsys, "--file", LAYOUT) == []


@pytest.mark.parametrize("path", ["$lib/Panel.svelte", "../../lib/Panel.svelte"])
def test_a_seal_in_the_layout_and_in_a_part_of_the_page_is_a_fault(app: Write, capsys: Capture, path: str) -> None:
    root = app({PAGE: _file("<Panel />", path), LAYOUT: _file(SEAL + REST), PANEL: _file(SEAL)})
    assert _marks(root, capsys) == [
        f"SV-07 {PAGE}:6 <Panel> gives a second seal from {PANEL}:5: {LAYOUT}:5 has the first"
    ]


def test_the_title_component_counts_as_an_h1(app: Write, capsys: Capture) -> None:
    root = app({PAGE: _file("<h1>a</h1>"), LAYOUT: _file(f'<PageTitle title="b" />{REST}')})
    assert len(_marks(root, capsys)) == 1


def test_a_part_with_a_seal_that_the_page_uses_2_times_is_a_fault(app: Write, capsys: Capture) -> None:
    root = app({PAGE: _file("<Panel />\n<Panel />", "$lib/Panel.svelte"), PANEL: _file(SEAL)})
    assert _marks(root, capsys) == [
        f"SV-07 {PAGE}:7 <Panel> gives a second seal from {PANEL}:5: {PANEL}:5 has the first"
    ]


def test_2_marks_in_1_file_give_1_finding(app: Write, capsys: Capture) -> None:
    root = app({PAGE: _file("<h1>a</h1>\n<h1>b</h1>")})
    assert _marks(root, capsys) == [f"SV-05 {PAGE}:6 <h1> gives a second h1: a page has 1"]


@pytest.mark.parametrize(
    ("page", "layout", "count"),
    [
        ("(app)/a/+page.svelte", "+layout.svelte", 1),
        ("(app)/a/+page.svelte", "(app)/+layout.svelte", 1),
        ("(app)/a/+page.svelte", "(shop)/+layout.svelte", 0),
        ("(app)/a/+page.svelte", "(app)/b/+layout.svelte", 0),
        ("(app)/a/+page@.svelte", "+layout.svelte", 1),
        ("(app)/a/+page@.svelte", "(app)/+layout.svelte", 0),
        ("(app)/a/+page@(app).svelte", "(app)/+layout.svelte", 1),
        ("(app)/a/+page@(app).svelte", "(app)/a/+layout.svelte", 0),
        ("(app)/a/+page@(app).svelte", "+layout.svelte", 1),
    ],
)
def test_a_page_has_the_layouts_above_it_up_to_a_reset(
    app: Write, capsys: Capture, page: str, layout: str, count: int
) -> None:
    root = app({f"{ROUTES}/{page}": _file("<h1>a</h1>"), f"{ROUTES}/{layout}": _file(f"<h1>b</h1>{REST}")})
    assert len(_marks(root, capsys)) == count


def test_a_layout_with_a_reset_leaves_the_layouts_between_out(app: Write, capsys: Capture) -> None:
    files = {
        "(app)/a/+page.svelte": "<h1>a</h1>",
        "(app)/a/+layout@.svelte": REST,
        "(app)/+layout.svelte": "<h1>b</h1>",
    }
    root = app({f"{ROUTES}/{name}": _file(body) for name, body in files.items()})
    assert _marks(root, capsys) == []


@pytest.mark.parametrize(
    ("page", "layout"),
    [
        ("<h1>a</h1>", "{#if title}<h1>b</h1>{/if}"),
        ("<h1>a</h1>", "<slot><h1>b</h1></slot>"),
        ("{#if a}<h1>a</h1>{/if}", "<h1>b</h1>"),
        ("<h2>a</h2>", "<h1>b</h1>"),
        (SEAL, '<h1>b</h1><Button label="b" />'),
    ],
)
def test_a_mark_that_the_page_does_not_always_show_is_no_fault(
    app: Write, capsys: Capture, page: str, layout: str
) -> None:
    root = app({PAGE: _file(page), LAYOUT: _file(layout + REST)})
    assert _marks(root, capsys) == []


@pytest.mark.parametrize("path", ["$lib/Gone.svelte", "#lib/Panel.svelte", "some-package/Panel.svelte"])
def test_a_part_that_is_not_found_gives_no_finding(app: Write, capsys: Capture, path: str) -> None:
    root = app({PAGE: _file(f"<Panel />{SEAL}", path), PANEL: _file(SEAL)})
    assert _marks(root, capsys) == []


def test_a_part_that_uses_itself_ends(app: Write, capsys: Capture) -> None:
    root = app({PAGE: _file("<Panel /><h1>a</h1>", "$lib/Panel.svelte"), PANEL: _file("<Panel />", "./Panel.svelte")})
    assert _marks(root, capsys) == []


def test_an_app_with_no_page_has_no_second_mark(app: Write) -> None:
    root = app({LAYOUT: _file("<h1>b</h1>")})
    facts, files = catalog(root), load(root)
    assert facts is not None
    assert second_marks(files, files, facts) == []
