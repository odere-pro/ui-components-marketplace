from __future__ import annotations

import pytest

from ui_astro import audit
from ui_astro.app import load
from ui_astro.catalog import catalog
from ui_astro.conftest import Write
from ui_astro.rules_page import second_marks

pytestmark = pytest.mark.req("AS-02")

Capture = pytest.CaptureFixture[str]
KIT = "import Button from '@odere-pro/ui-components-kit-astro/Button.astro';\n"
KIT += "import PageTitle from '@odere-pro/ui-components-kit-astro/PageTitle.astro';\n"
PAGE, LAYOUT, PANEL = "src/pages/a.astro", "src/layouts/App.astro", "src/Panel.astro"
SEAL = '<Button label="a" seal />'


def _file(body: str, *imports: str) -> str:
    lines = "".join(f"import {name.split('/')[-1].split('.')[0]} from '{name}';\n" for name in imports)
    return f"---\n{KIT}{lines}---\n{body}"


def _marks(root: object, capsys: Capture, *args: str) -> list[str]:
    audit.main(["--root", str(root), *args])
    return [line for line in capsys.readouterr().out.splitlines() if line.startswith(("AK-05", "AK-07"))]


@pytest.mark.parametrize("path", ["../layouts/App.astro", "@/layouts/App.astro", "~/layouts/App.astro"])
def test_an_h1_in_the_layout_and_in_the_page_is_a_fault_of_the_page(app: Write, capsys: Capture, path: str) -> None:
    root = app({PAGE: _file("<App><h1>a</h1></App>", path), LAYOUT: _file("<h1>b</h1><slot />")})
    wanted = [f"AK-05 {PAGE}:6 <h1> gives a second h1: {LAYOUT}:5 has the first"]
    assert _marks(root, capsys) == wanted
    assert _marks(root, capsys, "--file", PAGE) == wanted
    assert _marks(root, capsys, "--file", LAYOUT) == []


def test_a_seal_in_the_layout_and_in_a_part_of_the_page_is_a_fault(app: Write, capsys: Capture) -> None:
    page = _file("<App>\n<Panel /></App>", "../layouts/App.astro", "../Panel.astro")
    root = app({PAGE: page, LAYOUT: _file(f"{SEAL}<slot />"), PANEL: _file(SEAL)})
    assert _marks(root, capsys) == [
        f"AK-07 {PAGE}:8 <Panel> gives a second seal from {PANEL}:5: {LAYOUT}:5 has the first"
    ]


def test_the_title_component_counts_as_an_h1(app: Write, capsys: Capture) -> None:
    root = app(
        {PAGE: _file("<App><h1>a</h1></App>", "../layouts/App.astro"), LAYOUT: _file('<PageTitle title="b" /><slot />')}
    )
    assert len(_marks(root, capsys)) == 1


def test_a_part_with_a_seal_that_the_page_uses_2_times_is_a_fault(app: Write, capsys: Capture) -> None:
    root = app({PAGE: _file("<Panel />\n<Panel />", "../Panel.astro"), PANEL: _file(SEAL)})
    assert _marks(root, capsys) == [
        f"AK-07 {PAGE}:7 <Panel> gives a second seal from {PANEL}:5: {PANEL}:5 has the first"
    ]


def test_2_marks_in_1_file_give_1_finding(app: Write, capsys: Capture) -> None:
    root = app({PAGE: _file("<h1>a</h1>\n<h1>b</h1>")})
    assert _marks(root, capsys) == [f"AK-05 {PAGE}:6 <h1> gives a second h1: a page has 1"]


@pytest.mark.parametrize(
    ("page", "layout"),
    [
        ("<App><h1>a</h1></App>", "{title && <h1>b</h1>}<slot />"),
        ("<App><h1>a</h1></App>", "<slot><h1>b</h1></slot>"),
        ("<App>{a ? <h1>a</h1> : null}</App>", "<h1>b</h1><slot />"),
        ("{a && <App />}<h1>a</h1>", "<h1>b</h1><slot />"),
        ("<h1>a</h1>", "<h1>b</h1><slot />"),
        ("<App><h2>a</h2></App>", "<h1>b</h1><slot />"),
        (f"<App>{SEAL}</App>", '<h1>b</h1><Button label="b" /><slot />'),
    ],
)
def test_a_mark_that_the_page_does_not_always_show_is_no_fault(
    app: Write, capsys: Capture, page: str, layout: str
) -> None:
    root = app({PAGE: _file(page, "../layouts/App.astro"), LAYOUT: _file(layout)})
    assert _marks(root, capsys) == []


@pytest.mark.parametrize("path", ["../layouts/Gone.astro", "#layouts/App.astro", "some-package/App.astro"])
def test_a_layout_that_is_not_found_gives_no_finding(app: Write, capsys: Capture, path: str) -> None:
    root = app({PAGE: _file("<App><h1>a</h1></App>", path), LAYOUT: _file("<h1>b</h1><slot />")})
    assert _marks(root, capsys) == []


def test_a_part_that_uses_itself_ends(app: Write, capsys: Capture) -> None:
    root = app({PAGE: _file("<Panel /><h1>a</h1>", "../Panel.astro"), PANEL: _file("<Panel />", "./Panel.astro")})
    assert _marks(root, capsys) == []


def test_an_app_with_no_page_has_no_second_mark(app: Write) -> None:
    root = app({LAYOUT: _file("<h1>b</h1>")})
    facts, files = catalog(root), load(root)
    assert facts is not None
    assert second_marks(files, files, facts) == []
