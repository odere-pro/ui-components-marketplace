from __future__ import annotations

import pytest

from ui_svelte import audit
from ui_svelte.app import load
from ui_svelte.catalog import catalog
from ui_svelte.conftest import Write
from ui_svelte.rules_app import SOURCES, lost_filters

pytestmark = pytest.mark.req("SS-02")

Capture = pytest.CaptureFixture[str]
NAMES = ("DataTable", "FilterBar", "Table")
IMPORTS = "".join(f"import {name} from '@odere-pro/ui-components-kit-svelte/{name}.svelte';\n" for name in NAMES)
FRONT = f"<script>\n{IMPORTS}</script>\n"
FILTER = '<FilterBar table="orders" label="a" count={\'{caption}\'} filters={list} />'
PAGE = "src/routes/+page.svelte"
NO_TABLE = f"SV-11 {PAGE}:6 <FilterBar> has table 'orders', and no element of the app has that id: it stays hidden"


def _filters(capsys: Capture) -> list[str]:
    return [line for line in capsys.readouterr().out.splitlines() if line.startswith("SV-11")]


@pytest.mark.parametrize("other", ['<DataTable id="order" {csv} />', '<Table caption="orders" />', "<p>orders</p>"])
def test_a_filter_with_no_table_is_a_fault(app: Write, capsys: Capture, other: str) -> None:
    root = app({PAGE: FRONT + FILTER + other})
    for args in ([], ["--file", PAGE]):
        assert audit.main(["--root", str(root), *args]) == 1
        assert _filters(capsys) == [NO_TABLE]


@pytest.mark.parametrize(
    ("page", "others"),
    [
        ('<DataTable id="orders" />', {}),
        ('<Own id="orders" />', {}),
        ("<Own />", {"src/Own.svelte": FRONT + '<DataTable id="orders" />'}),
        ("<Own />", {"src/Own.svelte": FRONT + "<DataTable id={id} />"}),
        ("<Own />", {"src/Own.svelte": FRONT + "<Table {...rest} />"}),
        ("<Own />", {"src/own.svx": '<DataTable id="orders" />'}),
    ],
)
def test_a_filter_whose_table_is_in_the_app_is_no_fault(
    app: Write, capsys: Capture, page: str, others: dict[str, str]
) -> None:
    root = app({PAGE: FRONT + FILTER + page, **others})
    audit.main(["--root", str(root), "--file", PAGE])
    out = capsys.readouterr().out
    assert "audit: 1 file" in out
    assert "SV-11" not in out


def test_a_filter_with_a_table_from_code_is_not_judged(app: Write, capsys: Capture) -> None:
    root = app({PAGE: FRONT + "<FilterBar {table} label=\"a\" count={'{caption}'} filters={list} />"})
    assert audit.main(["--root", str(root)]) == 0
    assert _filters(capsys) == []


def test_an_app_with_no_filter_has_no_lost_filter(app: Write) -> None:
    root = app({PAGE: FRONT + "<p>x</p>"})
    facts, files = catalog(root), load(root, SOURCES)
    assert facts is not None
    assert lost_filters(files, files, facts) == []
