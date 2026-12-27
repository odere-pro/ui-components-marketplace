from __future__ import annotations

import pytest

from ui_react import audit
from ui_react.app import load
from ui_react.catalog import catalog
from ui_react.conftest import Write
from ui_react.rules_page import second_marks

pytestmark = pytest.mark.req("RS-02")

Capture = pytest.CaptureFixture[str]
KIT = "import Button from '@odere-pro/ui-components-kit-react/Button';\n"
KIT += "import PageTitle from '@odere-pro/ui-components-kit-react/PageTitle';\n"
APP, SHELL, PANEL = "src/App.tsx", "src/Shell.tsx", "src/parts/Panel.tsx"
SEAL = '<Button label="a" seal />'


def _file(body: str, *imports: str) -> str:
    lines = "".join(f"import {name.split('/')[-1].split('.')[0]} from '{name}';\n" for name in imports)
    return f"{KIT}{lines}export default () => <>{body}</>;\n"


def _marks(root: object, capsys: Capture, *args: str) -> list[str]:
    audit.main(["--root", str(root), *args])
    return [line for line in capsys.readouterr().out.splitlines() if line.startswith(("RK-05", "RK-07"))]


@pytest.mark.parametrize("path", ["./Shell.tsx", "./Shell", "@/Shell", "~/Shell.tsx"])
def test_an_h1_in_the_frame_of_the_app_and_in_a_view_is_a_fault(app: Write, capsys: Capture, path: str) -> None:
    root = app({APP: _file("<Shell><h1>a</h1></Shell>", path), SHELL: _file("<h1>b</h1>{children}")})
    wanted = [f"RK-05 {APP}:4 <h1> gives a second h1: {SHELL}:3 has the first"]
    assert _marks(root, capsys) == wanted
    assert _marks(root, capsys, "--file", APP) == wanted
    assert _marks(root, capsys, "--file", SHELL) == []


def test_a_part_that_is_the_index_file_of_a_folder_is_followed(app: Write, capsys: Capture) -> None:
    root = app({APP: _file(f"{SEAL}<Panel />", "./Panel"), "src/Panel/index.tsx": _file(SEAL)})
    assert _marks(root, capsys) == [
        f"RK-07 {APP}:4 <Panel> gives a second seal from src/Panel/index.tsx:3: {APP}:4 has the first"
    ]


def test_a_part_in_a_prop_counts(app: Write, capsys: Capture) -> None:
    root = app(
        {
            APP: _file("<Shell header={<Panel />}><h1>a</h1></Shell>", "./Shell", "./parts/Panel"),
            SHELL: _file("{header}{children}"),
            PANEL: _file('<PageTitle title="b" />'),
        }
    )
    assert len(_marks(root, capsys)) == 1


def test_a_fault_deep_in_the_app_is_told_1_time(app: Write, capsys: Capture) -> None:
    view = _file(f"{SEAL}<Panel />", "./parts/Panel")
    root = app({APP: _file("<View />", "./View"), "src/View.tsx": view, PANEL: _file(SEAL)})
    assert [line.split()[1] for line in _marks(root, capsys)] == ["src/View.tsx:4"]


def test_2_marks_in_1_return_give_1_finding(app: Write, capsys: Capture) -> None:
    root = app({APP: _file("<h1>a</h1><h1>b</h1>")})
    assert _marks(root, capsys) == [f"RK-05 {APP}:3 <h1> gives a second h1: a page has 1"]


@pytest.mark.parametrize(
    ("view", "shell"),
    [
        ("<Shell><h1>a</h1></Shell>", "{title && <h1>b</h1>}"),
        ("<Shell>{on ? <h1>a</h1> : null}</Shell>", "<h1>b</h1>"),
        ("{on && <Shell />}<h1>a</h1>", "<h1>b</h1>"),
        ("<h1>a</h1>", "<h1>b</h1>"),
        ("<Shell><h2>a</h2></Shell>", "<h1>b</h1>"),
    ],
)
def test_a_mark_that_the_view_does_not_always_show_is_no_fault(
    app: Write, capsys: Capture, view: str, shell: str
) -> None:
    root = app({APP: _file(view, "./Shell"), SHELL: _file(shell)})
    assert _marks(root, capsys) == []


def test_a_file_with_2_returns_is_not_followed(app: Write, capsys: Capture) -> None:
    two = f"{KIT}export const A = () => <h1>a</h1>;\nexport default () => <p>b</p>;\n"
    root = app({APP: _file("<Shell /><h1>a</h1>", "./Shell"), SHELL: two})
    assert _marks(root, capsys) == []


@pytest.mark.parametrize("path", ["./Gone", "#Shell", "some-package/Shell"])
def test_a_part_that_is_not_found_gives_no_finding(app: Write, capsys: Capture, path: str) -> None:
    root = app({APP: _file("<Shell /><h1>a</h1>", path), SHELL: _file("<h1>b</h1>")})
    assert _marks(root, capsys) == []


def test_a_part_that_uses_itself_ends(app: Write, capsys: Capture) -> None:
    root = app({APP: _file("<Panel /><h1>a</h1>", "./parts/Panel"), PANEL: _file("<Panel />", "./Panel")})
    assert _marks(root, capsys) == []


def test_an_app_with_no_view_has_no_second_mark(app: Write) -> None:
    root = app({"src/own.css": ".a { margin: 0 }"})
    facts, files = catalog(root), load(root)
    assert facts is not None
    assert second_marks(files, files, facts) == []
