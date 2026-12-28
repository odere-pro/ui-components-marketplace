from __future__ import annotations

from dataclasses import replace

import pytest

from ui_svelte import audit
from ui_svelte.app import load
from ui_svelte.catalog import catalog
from ui_svelte.conftest import Write
from ui_svelte.rules_app import SOURCES, lost_filters

pytestmark = pytest.mark.req("SS-02")

Capture = pytest.CaptureFixture[str]
NAMES = ("DataTable", "Field", "FilterBar", "Table")
IMPORTS = "".join(f"import {name} from '@odere-pro/ui-components-kit-svelte/{name}.svelte';\n" for name in NAMES)
FRONT = f"<script>\n{IMPORTS}</script>\n"
FILTER = '<FilterBar table="orders" label="a" count={\'{caption}\'} filters={list} />'
COUNT = "count={'{caption}'}"
PAGE = "src/routes/+page.svelte"
NO_TABLE = f"SV-11 {PAGE}:7 <FilterBar> has table 'orders', and no element of the app has that id: it stays hidden"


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


def _bar(targets: str) -> str:
    return f'<FilterBar {targets} label="a" {COUNT} filters={{list}} />'


@pytest.mark.parametrize(
    ("body", "fault"),
    [
        (_bar('list="tasks"'), "has list 'tasks', and no element of the app has that id: it stays hidden"),
        (
            _bar('list="tasks" searchField="find"') + '<ul id="tasks"></ul>',
            "has searchField 'find', and no element of the app has that id: the search does nothing",
        ),
        (_bar(""), "has no table and no list, so the page stops with an error: give 1 of the 2"),
        (
            _bar('table="orders" list="tasks"') + '<Table id="orders" /><ul id="tasks"></ul>',
            "has table and list, so the page stops with an error: give 1 of the 2",
        ),
    ],
)
def test_a_filter_with_a_wrong_target_is_a_fault(app: Write, capsys: Capture, body: str, fault: str) -> None:
    assert audit.main(["--root", str(app({PAGE: FRONT + body}))]) == 1
    assert _filters(capsys) == [f"SV-11 {PAGE}:7 <FilterBar> {fault}"]


@pytest.mark.parametrize(
    "body",
    [
        _bar('list="tasks" searchField="find"') + '<ul id="tasks"></ul><Field id="find" />',
        _bar('list="tasks"') + "<ul id={name}></ul>",
        _bar('list="tasks"') + "<div {...rest}></div>",
        _bar('table="orders" searchField="find"') + '<Table id="orders" /><Field id={name} />',
        _bar('table="orders" searchField="find"') + '<Table id="orders" /><input {...rest} />',
        _bar("{...bar}"),
        _bar("list={name} searchField={other}"),
    ],
)
def test_a_filter_with_a_right_or_an_unknown_target_is_no_fault(app: Write, capsys: Capture, body: str) -> None:
    audit.main(["--root", str(app({PAGE: FRONT + body}))])
    assert _filters(capsys) == []


def test_a_version_with_no_list_needs_no_list(app: Write) -> None:
    root = app({PAGE: FRONT + _bar("")})
    facts, files = catalog(root), load(root, SOURCES)
    bar = facts.get("FilterBar") if facts else None
    assert facts and bar
    old = replace(bar, props={name: prop for name, prop in bar.props.items() if name not in ("list", "searchField")})
    assert lost_filters(files, files, replace(facts, _read={"FilterBar": old})) == []


def test_an_app_with_no_filter_has_no_lost_filter(app: Write) -> None:
    root = app({PAGE: FRONT + "<p>x</p>"})
    facts, files = catalog(root), load(root, SOURCES)
    assert facts is not None
    assert lost_filters(files, files, facts) == []
