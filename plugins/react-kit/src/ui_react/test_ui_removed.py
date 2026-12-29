from __future__ import annotations

from collections.abc import Callable

import pytest

from ui_react import audit
from ui_react.conftest import Write, package

pytestmark = pytest.mark.req("RS-02")

Capture = pytest.CaptureFixture[str]
Run = Callable[[str, str], tuple[int, list[list[str]]]]
KIT = "@odere-pro/ui-components-kit-react"
PLACE = f"node_modules/{KIT}"
ROWS = "# {name}\n\n## Props\n\n| Prop | Type | Default | What it does |\n| --- | --- | --- | --- |\n{rows}"
OLD = """| `tone` | `string` | No value | The look |
| `look` | Removed | None | The prop `tone` replaces it |
| `gone` | Removed | required | Use the prop `tone` |
| `title` | Removed | None | Use `tone` |
| `onPick` | Removed | None | Use `onChange` |
| `onpick` | Removed | None | Use `onChange` |
| `value` | `string` | No value | The value |
| `defaultValue` | Removed | None | Use `value` |
"""
NEW = """| `look` | `'plain' \\| 'chip'` | `'plain'` | The look |
| `entry` | `Removed` | No value | A type with that name |
"""
FACTS = {
    "package.json": package("1.0.0"),
    "dist/facts/index.md": "facts of version 1.0.0.\n\n| Old | A part. | `Old.md` |\n| New | A part. | `New.md` |\n",
    "dist/facts/Old.md": ROWS.format(name="Old", rows=OLD),
    "dist/facts/New.md": ROWS.format(name="New", rows=NEW),
}
OWN = {f"{PLACE}/{name}": text for name, text in FACTS.items()}
REMOVED = "and the installed version removed it"


def _page(name: str, body: str) -> dict[str, str]:
    head = f"import {name} from '{KIT}/{name}';\nexport default function Page({{ look, rest }}) {{\n  return "
    return {"a.tsx": f"{head}{body};\n}}\n"}


@pytest.fixture
def run(bare: Write, capsys: Capture) -> Run:
    def _run(name: str, body: str) -> tuple[int, list[list[str]]]:
        code = audit.main(["--root", str(bare(OWN | _page(name, body)))])
        return code, [line.split(" ", 2)[::2] for line in capsys.readouterr().out.splitlines()[1:-1]]

    return _run


@pytest.mark.parametrize(
    ("prop", "text"),
    [
        ("dark", "The label in the dark mode was a prop. The prop `label` replaces it"),
        ("toLight", "The action text of the dark mode. `aria-pressed` replaces it"),
    ],
)
def test_a_removed_prop_of_the_installed_facts_names_its_replacement(
    app: Write, capsys: Capture, prop: str, text: str
) -> None:
    root = app(_page("ModeSwitch", f'<ModeSwitch label="Dark mode" {prop}="x" />'))
    assert audit.main(["--root", str(root)]) == 1
    out = capsys.readouterr().out.splitlines()[1:-1]
    assert [line.split()[0] for line in out] == ["RK-08"]
    assert out[0].endswith(f"<ModeSwitch> has the prop {prop}, {REMOVED}: {text}")


@pytest.mark.parametrize(
    ("body", "text"),
    [
        ('<Old look="plain" />', "look: The prop `tone` replaces it"),
        ("<Old look={look} {...rest} />", "look: The prop `tone` replaces it"),
        ('<Old gone="a" />', "gone: Use the prop `tone`"),
        ('<Old title="a" />', "title: Use `tone`"),
        ("<Old look={<b>x</b>} />", "look: The prop `tone` replaces it"),
        ('<Old look="{look}" />', "look: The prop `tone` replaces it"),
        ("<Old onPick={go} />", "onPick: Use `onChange`"),
        ("<Old onpick={go} />", "onpick: Use `onChange`"),
    ],
)
def test_a_removed_prop_gives_1_finding(run: Run, body: str, text: str) -> None:
    prop = text.split(":")[0]
    assert run("Old", body) == (1, [["RK-08", f"<Old> has the prop {prop}, {REMOVED}: {text.split(': ')[1]}"]])


def test_a_removed_prop_is_never_required(run: Run) -> None:
    assert run("Old", '<Old tone="a" />') == (0, [])


@pytest.mark.parametrize("body", ['<New look="chip" />', "<New look={look} />", '<New title="a" gone="b" entry="c" />'])
def test_a_prop_that_only_a_different_component_removed_is_right(run: Run, body: str) -> None:
    assert run("New", body) == (0, [])


def test_the_values_of_a_prop_that_a_different_component_removed_stay_checked(run: Run) -> None:
    assert run("New", '<New look="old" />') == (1, [["RK-08", "<New> has look 'old': use one of plain, chip"]])


def test_a_value_gets_no_advice_to_use_a_removed_default(bare: Write, capsys: Capture) -> None:
    head = f"import Old from '{KIT}/Old';\nexport default function Page() {{\n  const [name] = useState('');\n"
    root = bare(OWN | {"a.tsx": f"{head}  return <Old value={{name}} />;\n}}\n"})
    assert audit.main(["--root", str(root)]) == 0
    assert "defaultValue" not in capsys.readouterr().out
