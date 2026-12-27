from __future__ import annotations

import pytest

from ui_react import audit
from ui_react.app import load
from ui_react.catalog import catalog
from ui_react.conftest import Run, Write
from ui_react.rules_react import RULES

pytestmark = pytest.mark.req("RS-07")

Capture = pytest.CaptureFixture[str]
NAMES = ("Button", "Card", "Checkbox", "CheckboxGroup", "Dialog", "Field", "FilterBar", "Frame", "PageTitle", "Toast")
IMPORTS = "".join(f"import {name} from '@odere-pro/ui-components-kit-react/{name}';\n" for name in NAMES)
HEAD = f"""import {{ useState }} from 'react';
import WorkSummary from '@odere-pro/ui-components-kit-react/WorkSummary';
{IMPORTS}export default function Page({{ order }}) {{
  const [name, setName] = useState('');
  const [names, setNames] = useState<string[]>([]);
  const [on, setOn] = React.useState(false);
  return (
"""
FIRST = HEAD.count("\n") + 1
DIALOG = '<Dialog id="a" title="b" confirmLabel="c" cancelLabel="d" '
FIELD = '<Field label="a" name="b" '
HITS = [
    ("RK-12", '<Frame leftLabel="a"><nav slot="left">x</nav></Frame>', "use the prop left"),
    ("RK-12", '<Frame leftLabel="a"><PageTitle slot="header" title="b" /></Frame>', "use the prop header"),
    ("RK-12", '<Card title="a" foot={<p>x</p>} />', "it knows actions, children"),
    ("RK-12", '<Card title="a" footContent={on ? <p>x</p> : null} />', "it knows actions, children"),
    ("RK-12", FIELD + "icon={<b />} />", "it knows none"),
    ("RK-12", FIELD + ">x</Field>", "it knows none"),
    ("RK-12", '<Toast closeLabel="a"><b>x</b></Toast>', "it knows buttonIcon"),
    ("RK-13", DIALOG + "onconfirm={go} />", "write onConfirm"),
    ("RK-13", DIALOG + "on:confirm={go} />", "write onConfirm"),
    ("RK-13", '<Button label="a" on:click={go} />', "write onClick"),
    ("RK-13", '<Button label="a" onclick={go} />', "write onClick"),
    ("RK-13", '<Button label="a" onkeydown={go} />', "write onKeyDown"),
    ("RK-13", '<Button label="a" onown={go} />', "write onOwn"),
    ("RK-13", "<form onsubmit={go} />", "write onSubmit"),
    ("RK-13", "<WorkSummary {...work} onsummaryToggle={go} />", "write onSummaryToggle"),
    ("RK-13", "<WorkSummary {...work} onSummarytoggle={go} />", "write onSummaryToggle"),
    ("RK-13", FIELD + "onchange={go} />", "write onChange"),
    ("RK-13", FIELD + "value={name} />", "add it, or use defaultValue"),
    ("RK-13", '<Checkbox label="a" name="b" checked={on} />', "add it, or use defaultChecked"),
    ("RK-13", FIELD + "value={name} onChange={setName} />", "write onChange={(_, value) => setName(value)}"),
    ("RK-13", "<CheckboxGroup {...group} onChange={setNames} />", "write onChange={(_, value) => setNames(value)}"),
    ("RK-14", '<Button label="Delete {order}" />', "write label={`…${order}…`}"),
    ("RK-14", "<Button label={'Delete {name}'} />", "write label={`…${name}…`}"),
]
MISSES = [
    '<Frame leftLabel="a" left={<b>x</b>}><my-part><b slot="left">x</b></my-part></Frame>',
    '<Frame leftLabel="a" left={<b slot="left">x</b>}>x</Frame>',
    '<Card title="a" actions={<b>x</b>}>x</Card>',
    '<Card title="a">{/* nothing */}</Card>',
    '<Card title="a" onClick={() => show(<b>x</b>)} />',
    '<Own foot={<b />} onclick={go}><b slot="foot">x</b></Own>',
    FIELD + "></Field>",
    DIALOG + "onConfirm={go} onDismiss={go} onClick={go} ref={dialog} />",
    "<WorkSummary {...work} onSummaryToggle={go} />",
    "<my-part onown={go}>x</my-part>",
    FIELD + "value={name} onChange={(_, value) => setName(value)} />",
    FIELD + "value={name} onChange={(event) => setName(event.target.value)} />",
    FIELD + "value={order} />",
    FIELD + 'value="x" />',
    FIELD + "value={name} {...rest} />",
    FIELD + "defaultValue={name} onChange={save} />",
    '<Checkbox label="a" name="b" checked />',
    '<Button label="a" value={name} />',
    '<FilterBar table={id} label="a" filters={filters} count="{shown} of {total} rows in {caption}" />',
    '<Button label="Write {gone} here" /><Button label={`Delete ${order}`} data-x="{order}" />',
    '<p title="{order}">{order}</p>',
    '{((shown) => <FilterBar table={id} label="a" filters={filters} count="{shown} rows" />)(1)}',
]


@pytest.fixture
def run(app: Write, capsys: Capture) -> Run:
    def _run(body: str) -> tuple[int, list[str]]:
        code = audit.main(["--root", str(app({"a.tsx": f"{HEAD}{body}\n  );\n}}\n"}))])
        return code, capsys.readouterr().out.splitlines()[1:-1]

    return _run


@pytest.mark.parametrize(("rule", "body", "advice"), HITS)
def test_a_part_that_react_drops_without_an_error_is_a_fault(run: Run, rule: str, body: str, advice: str) -> None:
    code, out = run(body)
    assert code == 1
    assert [line.split()[:2] for line in out] == [[rule, f"a.tsx:{FIRST}"]]
    assert out[0].endswith(advice)


@pytest.mark.parametrize("body", MISSES)
def test_a_near_miss_gives_no_finding(run: Run, body: str) -> None:
    assert run(body) == (0, [])


def test_each_rule_finds_a_fault_in_the_table(app: Write) -> None:
    root = app({f"{at}.tsx": f"{HEAD}{body});}}" for at, (_, body, _) in enumerate(HITS)})
    facts, files = catalog(root), load(root)
    assert facts is not None
    for rule in RULES:
        assert any(list(rule(file, facts)) for file in files), rule.__name__
