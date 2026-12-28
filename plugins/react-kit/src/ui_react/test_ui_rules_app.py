from __future__ import annotations

from dataclasses import replace

import pytest

from ui_react import audit
from ui_react.app import PAGES, load
from ui_react.catalog import catalog
from ui_react.conftest import Write
from ui_react.rules_app import growing_grids, lost_filters

pytestmark = pytest.mark.req("RS-02")

Capture = pytest.CaptureFixture[str]
NAMES = ("DataTable", "Field", "FilterBar", "Table")
IMPORTS = "".join(f"import {name} from '@odere-pro/ui-components-kit-react/{name}';\n" for name in NAMES)
FILTER = '<FilterBar table="orders" label="a" count="{caption}" filters={list} />'
COUNT = 'count="{caption}"'
PAGE = "src/pages/Orders.tsx"
STYLE = "src/pages/Orders.css"
NO_TABLE = f"RK-11 {PAGE}:5 <FilterBar> has table 'orders', and no element of the app has that id: it stays hidden"
TABLE = "<section><Table {...rows} /></section>"
GRID = ".b { display: grid; %s }"
GRIDS = [
    (GRID % "", f'<div className="a b">{TABLE}</div>'),
    (GRID % "grid-template-columns: 1fr;", f'<div className="b">{TABLE}</div>'),
    (GRID % "", f"<div className={{styles.b}}>{{rows.map((r) => {TABLE})}}</div>"),
    (GRID % "", f"<div className='b' id='x'><Own side={{{TABLE}}} /></div>"),
]
SAFE = [
    (GRID % "", '<div className="b"><Table {...rows} /></div>'),
    (GRID % "", '<div className="b">{on && <Table {...rows} />}</div>'),
    (GRID % "grid-template-columns: minmax(0, 1fr);", f'<div className="b">{TABLE}</div>'),
    (GRID % "grid-template-columns: 200px 400px;", f'<div className="b">{TABLE}</div>'),
    (GRID % "", f'<div className="b"><section><p>x</p></section></div><div><section>{TABLE}</section></div>'),
    (".b { display: flex }", f'<div className="b">{TABLE}</div>'),
    (".b > p { display: grid }", f'<div className="b">{TABLE}</div>'),
]
SIDEWAYS = "so a phone scrolls the page sideways: set grid-template-columns: minmax(0, 1fr)"


def _view(body: str) -> str:
    return f"{IMPORTS}export default () => <>{body}</>;\n"


def _filters(capsys: Capture) -> list[str]:
    return [line for line in capsys.readouterr().out.splitlines() if line.startswith("RK-11")]


@pytest.mark.parametrize("other", ['<DataTable id="order" csv={csv} />', '<Table caption="orders" />', "<p>orders</p>"])
def test_a_filter_with_no_table_is_a_fault(app: Write, capsys: Capture, other: str) -> None:
    root = app({PAGE: _view(FILTER + other)})
    for args in ([], ["--file", PAGE]):
        assert audit.main(["--root", str(root), *args]) == 1
        assert _filters(capsys) == [NO_TABLE]


@pytest.mark.parametrize(
    ("page", "others"),
    [
        ('<DataTable id="orders" />', {}),
        ("<DataTable id={'orders'} />", {}),
        ('<Own id="orders" />', {}),
        ("<Own />", {"src/Own.tsx": _view('<DataTable id="orders" />')}),
        ("<Own />", {"src/Own.tsx": _view("<DataTable id={id} />")}),
        ("<Own />", {"src/Own.tsx": _view("<Table {...rest} />")}),
        ("<Own />", {"src/own.jsx": _view('<DataTable id="orders" />')}),
    ],
)
def test_a_filter_whose_table_is_in_the_app_is_no_fault(
    app: Write, capsys: Capture, page: str, others: dict[str, str]
) -> None:
    root = app({PAGE: _view(FILTER + page), **others})
    audit.main(["--root", str(root), "--file", PAGE])
    out = capsys.readouterr().out
    assert "audit: 1 file" in out
    assert "RK-11" not in out


def test_a_filter_with_a_table_from_code_is_not_judged(app: Write, capsys: Capture) -> None:
    root = app({PAGE: _view('<FilterBar table={table} label="a" count="{caption}" filters={list} />')})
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
    assert audit.main(["--root", str(app({PAGE: _view(body)}))]) == 1
    assert _filters(capsys) == [f"RK-11 {PAGE}:5 <FilterBar> {fault}"]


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
    audit.main(["--root", str(app({PAGE: _view(body)}))])
    assert _filters(capsys) == []


def test_a_version_with_no_list_needs_no_list(app: Write) -> None:
    root = app({PAGE: _view(_bar(""))})
    facts, files = catalog(root), load(root, PAGES)
    bar = facts.get("FilterBar") if facts else None
    assert facts and bar
    old = replace(bar, props={name: prop for name, prop in bar.props.items() if name not in ("list", "searchField")})
    assert lost_filters(files, files, replace(facts, _read={"FilterBar": old})) == []


def test_an_app_with_no_filter_has_no_lost_filter(app: Write) -> None:
    root = app({PAGE: _view("<p>x</p>")})
    facts, files = catalog(root), load(root, PAGES)
    assert facts is not None
    assert lost_filters(files, files, facts) == []


@pytest.mark.parametrize(("css", "body"), GRIDS)
def test_a_grid_that_grows_with_a_table_is_a_fault(app: Write, capsys: Capture, css: str, body: str) -> None:
    root = app({STYLE: f"\n{css}", PAGE: _view(body)})
    for args in ([], ["--file", PAGE], ["--file", STYLE]):
        assert audit.main(["--root", str(root), *args]) == 1
        assert capsys.readouterr().out.splitlines()[1:-1] == [
            f"RK-10 {STYLE}:2 the grid .b of {PAGE} grows with <Table>, {SIDEWAYS}"
        ]


@pytest.mark.parametrize(("css", "body"), SAFE)
def test_a_grid_that_keeps_its_width_is_no_fault(app: Write, css: str, body: str) -> None:
    assert audit.main(["--root", str(app({"a.css": css, PAGE: _view(body)}))]) == 0


@pytest.mark.parametrize(("line", "code"), [("import s from './b.module.css';\n", 1), ("", 0)])
def test_a_css_module_reaches_only_the_page_that_imports_it(app: Write, line: str, code: int) -> None:
    page = line + _view(f"<div className={{s.b}}>{TABLE}</div>")
    assert audit.main(["--root", str(app({"src/pages/b.module.css": GRID % "", PAGE: page}))]) == code


@pytest.mark.parametrize(
    ("style", "code"),
    [
        ("display: 'grid', gap: 'var(--ui-space-7)'", 1),
        ("display: 'grid', gridTemplateColumns: 'minmax(0, 1fr)'", 0),
        ("display: 'flex'", 0),
    ],
)
def test_a_grid_in_a_style_prop_is_judged_too(app: Write, capsys: Capture, style: str, code: int) -> None:
    root = app({PAGE: _view(f"<div style={{{{ {style} }}}}>{TABLE}</div>"), "b.tsx": _view("<p>x</p>")})
    assert audit.main(["--root", str(root)]) == code
    assert (f"RK-10 {PAGE}:5 the grid <div> grows with <Table>, {SIDEWAYS}" in capsys.readouterr().out) == bool(code)
    assert audit.main(["--root", str(root), "--file", "b.tsx"]) == 0


def test_an_app_with_no_style_has_no_grid(app: Write) -> None:
    root = app({PAGE: _view(TABLE)})
    facts, files = catalog(root), load(root, PAGES)
    assert facts is not None
    assert growing_grids(files, files, facts) == []
