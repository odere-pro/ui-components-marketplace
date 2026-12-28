from __future__ import annotations

import pytest

from ui_svelte import audit
from ui_svelte.app import load
from ui_svelte.catalog import catalog
from ui_svelte.conftest import Run, Write
from ui_svelte.rules_svelte import RULES

pytestmark = pytest.mark.req("SS-07")

Capture = pytest.CaptureFixture[str]
NAMES = ("Button", "Card", "CheckboxGroup", "Dialog", "Field", "FilterBar", "Frame", "PageTitle", "WorkSummary")
IMPORTS = "".join(f"  import {name} from '@odere-pro/ui-components-kit-svelte/{name}.svelte';\n" for name in NAMES)
SCRIPT = f"<script>\n{IMPORTS}  const known = 1;\n</script>\n"
DIALOG = '<Dialog id="a" title="b" confirmLabel="c" cancelLabel="d" '
FILTER = '<FilterBar {table} label="a" {filters} count='
HITS = [
    ("SV-12", '<Frame leftLabel="a"><nav slot="left">x</nav></Frame>', "use {#snippet left()}"),
    ("SV-12", '<Frame leftLabel="a"><PageTitle slot="header" title="b" /></Frame>', "use {#snippet header()}"),
    ("SV-12", '<Card title="a">{#snippet foot()}x{/snippet}</Card>', "it knows actions, children"),
    ("SV-12", '<Field label="a" name="b">{#snippet icon()}x{/snippet}</Field>', "it knows none"),
    ("SV-13", DIALOG + "on:confirm={go} />", "write onconfirm"),
    ("SV-13", DIALOG + "onConfirm={go} />", "write onconfirm"),
    ("SV-13", '<Button label="a" on:click|once={go} />', "write onclick"),
    ("SV-13", '<Button label="a" onClick={go} />', "write onclick"),
    ("SV-13", "<WorkSummary {...work} onsummarytoggle={go} />", "write onsummaryToggle"),
    ("SV-13", "<WorkSummary {...work} on:summaryToggle={go} />", "write onsummaryToggle"),
    ("SV-13", "<Button bind:label={name} />", "read it from the form or an event"),
    ("SV-13", '<Field name="b" bind:label={name} />', "write bind:filledLabel, bind:value"),
    ("SV-13", "<CheckboxGroup {...group} bind:label={name} />", "write bind:filledLabel, bind:values"),
    ("SV-14", FILTER + '"{shown} of {total} rows in {caption}" />', "write count={'…'}"),
    ("SV-14", '<Button label="Delete {order}" />', "write label={'…'}"),
]
MISSES = [
    '<Frame leftLabel="a">{#snippet left()}x{/snippet}<my-part><b slot="left">x</b></my-part></Frame>',
    '<Card title="a">{#snippet children()}x{/snippet}</Card>',
    '{#snippet foot()}x{/snippet}<Own>{#snippet foot()}x{/snippet}<b slot="foot">x</b></Own>',
    '<Card title="a">{#if on}{#snippet foot()}x{/snippet}{/if}</Card>',
    DIALOG + "onconfirm={go} ondismiss={go} onclick={go} bind:this={dialog} />",
    "<WorkSummary {...work} onsummaryToggle={go} />",
    "<Own on:go={go} onGo={go} bind:value={name} title='{gone}' />",
    '<Field label="a" name="b" bind:value={name} />',
    "<CheckboxGroup {...group} bind:values={names} />",
    "<button hidden on:click={go}>x</button>",
    FILTER + "{'{shown} of {total} rows in {caption}'} />",
    '{#each orders as order}<Button label="Delete {order}" />{/each}',
    '<Button label="Delete {known}" /><Button label="Delete {order.name}" data-x="{gone}" />',
]


@pytest.fixture
def run(app: Write, capsys: Capture) -> Run:
    def _run(body: str) -> tuple[int, list[str]]:
        code = audit.main(["--root", str(app({"a.svelte": f"{SCRIPT}{body}\n"}))])
        return code, capsys.readouterr().out.splitlines()[1:-1]

    return _run


@pytest.mark.parametrize(("rule", "body", "advice"), HITS)
def test_a_part_that_svelte_drops_without_an_error_is_a_fault(run: Run, rule: str, body: str, advice: str) -> None:
    code, out = run(body)
    assert code == 1
    assert [line.split()[:2] for line in out] == [[rule, f"a.svelte:{SCRIPT.count(chr(10)) + 1}"]]
    assert out[0].endswith(advice)


@pytest.mark.parametrize("body", MISSES)
def test_a_near_miss_gives_no_finding(run: Run, body: str) -> None:
    assert run(body) == (0, [])


def test_each_rule_finds_a_fault_in_the_table(app: Write) -> None:
    root = app({f"{at}.svelte": SCRIPT + body for at, (_, body, _) in enumerate(HITS)})
    facts, files = catalog(root), load(root)
    assert facts is not None
    for rule in RULES:
        assert any(list(rule(file, facts)) for file in files), rule.__name__


def test_a_part_whose_facts_name_a_binding_takes_it(app: Write) -> None:
    page = (
        "<script>\nimport Field from '@odere-pro/ui-components-kit-svelte/Field.svelte';\n</script>\n"
        "<Field bind:value={a} />"
    )
    root = app({"a.svelte": page})
    (root / "node_modules").unlink()
    place = "node_modules/@odere-pro/ui-components-kit-svelte"
    index = "facts of version 1.0.0.\n\n| Field | A field. | `Field.md` |\n"
    field = "# Field\n\n## Props\n\n| Prop | Type | Default | Help |\n| --- | --- | --- | --- |\n"
    field += "| `value` | `string` | No value | The value. It works with `bind:value` |\n"
    facts = {f"{place}/dist/facts/index.md": index, f"{place}/dist/facts/Field.md": field}
    app({f"{place}/package.json": '{"version": "1.0.0"}', **facts})
    assert audit.main(["--root", str(root)]) == 0
