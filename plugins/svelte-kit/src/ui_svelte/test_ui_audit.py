from __future__ import annotations

import re
from pathlib import Path

import pytest

from ui_svelte import audit
from ui_svelte.app import File, load
from ui_svelte.catalog import catalog
from ui_svelte.conftest import Run, Write
from ui_svelte.rules_markup import RULES as MARKUP_RULES
from ui_svelte.rules_package import undeclared
from ui_svelte.rules_style import RULES as STYLE_RULES

pytestmark = pytest.mark.req("SS-02")

Capture = pytest.CaptureFixture[str]
NAMES = (
    "Button",
    "Card",
    "DataTable",
    "DocLayout",
    "EmptyState",
    "Field",
    "Markdown",
    "PageTitle",
    "Part",
    "Section",
    "Table",
)
IMPORTS = "".join(f"import {name} from '@odere-pro/ui-components-kit-svelte/{name}.svelte';\n" for name in NAMES)
IMPORTED = re.compile(r"@odere-pro/ui-components-kit-svelte/(\w+)\.svelte")
EXAMPLE = re.compile(r"```svelte\n(.*?)```", re.S)


@pytest.fixture
def run(app: Write, capsys: Capture) -> Run:
    def _run(body: str, name: str = "a.svelte") -> tuple[int, list[str]]:
        front = f"<script>\n{IMPORTS}</script>\n" if name.endswith(".svelte") else ""
        code = audit.main(["--root", str(app({name: front + body}))])
        return code, capsys.readouterr().out.splitlines()[1:-1]

    return _run


def _grid(inner: str, columns: str) -> str:
    style = f"<style>.b {{ display: grid; {columns} }}</style>"
    return f'{style}<div class="a b">{inner}</div>'


HITS = {
    "SV-01": [
        "<button>Save</button>",
        "{#each list as x}<button>Don't {x}</button>{/each}",
        "<table><tr><td>x</td></tr></table>",
        "<dialog>x</dialog>",
        '<input aria-label="q" />',
        '<input aria-label="q" type="email" />',
        '<input aria-label="q" type="checkbox" />',
        '<select aria-label="q"><option>x</option></select>',
        '<textarea aria-label="q"></textarea>',
        '<input aria-label="q" type="file" />',
        "<blockquote>x</blockquote>",
        "<p>a</p><hr /><p>b</p>",
        '<div id="a" popover>x</div>',
        '<ul role="menu"><li>x</li></ul>',
        "<details><summary>x</summary><p>y</p></details>",
        "<p>Press <kbd>Ctrl</kbd></p>",
        '<div role="tablist"><button role="tab">x</button></div>',
        '<nav aria-label="Breadcrumb"><a href="/a/">a</a></nav>',
        '<nav aria-label="Pagination"><a href="/2/">2</a></nav>',
        '<meter value="4" max="9" />',
        '<div role="progressbar">x</div>',
        '<div role="dialog">x</div>',
        '<div role="alertdialog">x</div>',
        '<span role="tooltip">x</span>',
        '<div role="separator" />',
        '<nav popover="auto" aria-label="Main">x</nav>',
    ],
    "SV-02": [
        "<style>.a { color: #fff }</style>",
        "<style>.a { background: white url('a.png') }</style>",
        "<style>.a { border: 1px solid rgb(0 0 0 / 10%) }</style>",
        "<style>.a { color: var(--x, #abc) }</style>",
        "<style>.a { background-image: linear-gradient(oklch(1 0 0), transparent) }</style>",
        '<p style="color: red">x</p>',
    ],
    "SV-03": [
        "<style>.a { padding: 12px }</style>",
        "<style>.a { margin: 0 auto 1rem }</style>",
        "<style>.a { gap: calc(var(--ui-space-1) + 4px) }</style>",
        "<style>.a { font-size: 14px }</style>",
        "<style>.a { border-top-left-radius: 4px }</style>",
        "<style>@media (min-width: 10px) { .a { padding-inline: 5px } }</style>",
    ],
    "SV-04": [
        "<style>.ui-button { opacity: 1 }</style>",
        "<style>:global(.x .ui-doc-layout > a) { opacity: 1 }</style>",
        '<span class="x ui-button">x</span>',
        "<span class={['x', on && 'ui-button']}>x</span>",
        "<span class={{ 'ui-button': on }}>x</span>",
    ],
    "SV-05": [
        "<h1>a</h1><h1>b</h1>",
        "<h2>a</h2><h4>b</h4>",
        "<h2>a</h2>{#if on}<h4>b</h4>{/if}",
        "{#each list as x}<h2>a</h2><h4>b</h4>{/each}",
        '<h1>a</h1><Card title="b" />',
        '<h1>a</h1><Card title="b" level={4} />',
        '<DocLayout title="a" leftLabel="b"><h1>c</h1></DocLayout>',
        '<PageTitle title="a" /><Part id="a" number="1" kicker="b" title="c" />',
        '<PageTitle title="a" /><Markdown text="# b" texts={t} />',
        '<PageTitle title="a" /><Markdown text="# b" texts={t} omitTitle={false} />',
    ],
    "SV-06": [
        '<input type="color" name="a" />',
        '<label for="b">B</label><input type="color" id="a" />',
        '<input type="color" aria-label="" />',
        '<img src="a.png" />',
    ],
    "SV-07": [
        '<Button label="a" seal /><Button label="b" seal={true} />',
        '<Button label="a" seal /><EmptyState title="a" text="b" buttonLabel="c" seal />',
    ],
    "SV-10": [
        _grid("<section><Table {...t} /></section>", ""),
        _grid("<section><Table {...t} /></section>", "grid-template-columns: 1fr;"),
        _grid("{#each rows as r}<Card title='a' text='b'><DataTable {...r} /></Card>{/each}", ""),
    ],
    "SV-08": [
        "<Button />",
        '<Button label="a" variant="primary" />',
        '<Field label="a" name="b" options={list} />',
        '<Field label="a" name="b" placeholder="c" />',
        "IMPORT",
        "NAMED",
    ],
}
SCRIPTS = {
    "IMPORT": "<script module>\nimport Pie from '@odere-pro/ui-components-kit-svelte/PieChart.svelte';\n</script>",
    "NAMED": "<script module>\nimport { Button as B } from '@odere-pro/ui-components-kit-svelte';\n</script>",
}
PLAIN = "<select aria-label='x' /><hr /><details /><kbd>x</kbd><p role='tablist' />"
MISSES = [
    _grid("<Table {...t} />", ""),
    _grid("{#if on}<Table {...t} />{/if}", ""),
    _grid("<section><Table {...t} /></section>", "grid-template-columns: minmax(0, 1fr);"),
    _grid("<section><Table {...t} /></section>", "grid-template-columns: 200px 400px;"),
    _grid("<section><p>x</p></section>", ""),
    _grid("<section><p>x</p></section>", "") + "<div><section><Table {...t} /></section></div>",
    _grid("<section><Table {...t} /></section>", "").replace("display: grid", "display: flex"),
    "<!-- <button>x</button> -->",
    "{/* <table></table> */}",
    "<svelte:head>{@html `<table></table>`}</svelte:head>",
    "<p>{'<button>'}</p>",
    '<svg><figure>x</figure></svg><input type="hidden" /><input aria-label="q" type="color" />',
    "<input {...rest} /><input aria-label='q' type={kind} />",
    "<style>.a { --ui-color-page: #fff; --own: #000 }</style>",
    "<style>.a { color: var(--ui-color-text); background: transparent; border-color: currentColor }</style>",
    "<style>.red { color: var(--red); background: url('white.png'); content: '#fff' }</style>",
    "<style>@media print { .a { color: #000; padding: 12px } }</style>",
    "<style>.a { border: 1px solid; width: 340px; margin: -1px; padding: 0 2em; gap: var(--ui-space-4) }</style>",
    "<style>/* color: #fff; padding: 12px */ .a { transition: color 1s; animation: tan 1s }</style>",
    "<style>.ui-shell { opacity: 1 } .gui-button { opacity: 1 } .ui-buttons { opacity: 1 }</style>",
    '<span class="ui-shell gui-button">x</span><Button label="a" class="ui-button" />',
    "{#if a}<h1>a</h1>{:else}<h1>b</h1>{/if}",
    "<h2>a</h2><h3>b</h3><h2>c</h2>",
    "{#if a}<h3>a</h3>{:else}<h5>b</h5>{/if}",
    "<h2>a</h2><Own /><h4>b</h4>",
    "<h3>a</h3>",
    '<h1>a</h1><Section id="b" title="b" /><Card title="c" />',
    '<h1>a</h1><Card title="b" level={level} /><h4>c</h4>',
    '<h1>a</h1><Card title="b" text="x" level={2} />',
    '<DocLayout title="a" leftLabel="b"><Part id="a" number="1" kicker="b" title="c" level={2} /></DocLayout>',
    '<label>a <input type="color" /></label><label for="a">a</label><input type="color" id="a" />',
    '<input type="color" id={id} /><input type="color" {...rest} /><input type="color" aria-labelledby="x" />',
    '<Own><input type="color" /></Own><img alt="" /><img {...rest} />',
    '<form><button type="submit" hidden></button></form><button role="menuitem">x</button><Own popover role="menu" />',
    "<ul><li><a href='/a/'>a</a></li></ul><fieldset><legend>a</legend></fieldset><p role={role}>x</p>",
    '<button role="tab">x</button><section role="tabpanel">x</section><Own role="tablist" /><summary>x</summary>',
    '<nav aria-label="Main"><a href="/a/">a</a></nav><nav aria-label={path}>x</nav><nav>x</nav>',
    '<li role="separator" /><div role="separator" tabindex="0" aria-valuenow="4" /><Own role="dialog" />',
    '<DocLayout title="a" leftLabel="b"><Markdown text="# b" texts={t} omitTitle /></DocLayout>',
    '<PageTitle title="a" /><Markdown text="# b" texts={t} omitTitle={shown} /><h2>c</h2>',
    "<p>{'<details>'}</p><!-- <kbd>x</kbd> -->",
    '<Button label="a" seal /><Button label="b" seal={false} />',
    '{#if a}<Button label="a" seal />{:else}<Button label="b" seal />{/if}',
    '<Button {...rest} /><Button label="a" onclick={go} data-x="1" class={["a", on && "b"]} {@attach note} />',
    '<Button {label} variant={look} /><Field label="a" name="b" type="email" />',
    "<Own onClick={go} variant='x' options={list} />",
    '<Button label="a" name="b" value="c" type="button" title="d" disabled size="1" role="tab" />',
    '<input type="color" id="{uid}-a" /><label for="{uid}-a">a</label>',
    '{#each levels as level}<Card title="a" text="b" level="{level}" />{/each}',
]


@pytest.mark.parametrize(("rule", "body"), [(rule, body) for rule, bodies in HITS.items() for body in bodies])
def test_each_fault_gives_its_rule_and_its_line(run: Run, rule: str, body: str) -> None:
    body = SCRIPTS.get(body, body)
    code, out = run(f"\n{body}")
    assert code == 1
    assert {line.split()[0] for line in out} == {rule}
    line = IMPORTS.count("\n") + (5 if body in SCRIPTS.values() else 4)
    assert out[-1].split()[1] == f"a.svelte:{line}"


@pytest.mark.parametrize(
    ("body", "advice"),
    [
        ("<button>x</button>", "use Button"),
        ("<table></table>", "use Table or DataTable"),
        ("<dialog></dialog>", "use Dialog"),
        ("<select aria-label='q'></select>", "use Select"),
        ("<select aria-label='q' multiple></select>", "use MultiSelect"),
        ("<textarea aria-label='q'></textarea>", "use TextArea"),
        ("<input aria-label='q' type='file' />", "use FileField"),
        ("<input aria-label='q' type='range' />", "use Slider"),
        ("<input aria-label='q' type='radio' />", "use OptionGroup or Option"),
        ("<input aria-label='q' type='date' />", "use Field"),
        ("<input aria-label='q' role='combobox' />", "use Autocomplete"),
        ("<details><summary>x</summary></details>", "use Disclosure"),
        ("<kbd><kbd>Ctrl</kbd> <kbd>K</kbd></kbd>", "use Kbd"),
        ("<ul role='tablist'><li role='tab'>x</li></ul>", "use Tabs"),
        ("<div popover='auto'>x</div>", "use Popover or Menu"),
        ("<div popover='auto' role='dialog'>x</div>", "use Popover"),
        ("<nav aria-label='You are here: breadcrumbs'>x</nav>", "use Breadcrumbs"),
        ("<nav aria-label='Pagination of the orders'>x</nav>", "use Pager"),
        ("<meter />", "use BarList or BulletChart"),
        ("<p role='progressbar'>x</p>", "use ProgressBar"),
        ("<p role='alertdialog'>x</p>", "use Dialog"),
        ("<p role='tooltip'>x</p>", "use Tooltip"),
        ("<p role='separator'>x</p>", "use Divider"),
        ("<input aria-label='q' type='checkbox' />", "use Checkbox"),
        ("<input aria-label='q' />", "use Field"),
    ],
)
def test_plain_html_names_the_component_to_use(run: Run, body: str, advice: str) -> None:
    code, out = run(body)
    assert (code, [line.rsplit(": ", 1)[1] for line in out]) == (1, [advice])


@pytest.mark.parametrize("body", MISSES)
def test_a_near_miss_gives_no_finding(run: Run, body: str) -> None:
    assert run(body) == (0, [])


def test_each_rule_finds_a_fault_in_the_table(app: Write) -> None:
    unknown = {"z.svelte": SCRIPTS["IMPORT"]}
    bodies = {
        f"{rule}-{n}.svelte": f"<script>\n{IMPORTS}</script>\n{body}"
        for rule in HITS
        for n, body in enumerate(HITS[rule])
    }
    root = app({**bodies, **unknown})
    facts, files = catalog(root), load(root)
    assert facts is not None
    for rule in (*MARKUP_RULES, *STYLE_RULES):
        assert any(list(rule(file, facts)) for file in files), rule.__name__


def test_the_faults_of_the_sample_app(fixtures: Path, capsys: Capture) -> None:
    assert audit.main([str(fixtures / "shop-faults")]) == 1
    found = [line.split()[0:2] for line in capsys.readouterr().out.splitlines()[1:-1]]
    assert sorted({rule for rule, _ in found}) == [f"SV-0{n}" for n in range(1, 9)] + ["SV-13"]
    assert len(found) == 11


def test_the_clean_app_has_no_finding(fixtures: Path, capsys: Capture) -> None:
    assert audit.main(["--root", str(fixtures / "shop-clean")]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "audit: 4 files, 0 findings, 0 not read"


def test_the_examples_of_the_facts_give_no_finding(app: Write, fixtures: Path, capsys: Capture) -> None:
    folder = fixtures / "node_modules/@odere-pro/ui-components-kit-svelte/dist/facts"
    names = {path.stem for path in folder.glob("*.md")}
    pages = {
        f"src/{path.stem}.svelte": text
        for path in folder.rglob("*.md")
        for text in EXAMPLE.findall(path.read_text(encoding="utf-8"))
        if set(IMPORTED.findall(text)) <= names
    }
    assert len(pages) > 60
    code = audit.main(["--root", str(app(pages))])
    assert (code, capsys.readouterr().out.splitlines()[1:-1]) == (0, [])


def test_an_import_of_a_package_that_the_app_does_not_name_is_a_fault(app: Write, capsys: Capture) -> None:
    page = (
        "<script>\nimport { add16 } from '@odere-pro/ui-components-kit-icons';\n"
        "import '@odere-pro/ui-components-kit-css/theme.css';\n</script>\n"
    )
    root = app(
        {
            "package.json": '{"dependencies": {"@odere-pro/ui-components-kit-css": "1.0.0"}}',
            "src/a.svelte": page,
            "src/b.css": "",
        }
    )
    assert audit.main(["--root", str(root)]) == 1
    fault = (
        "SV-09 src/a.svelte:2 @odere-pro/ui-components-kit-icons is not in package.json: add it as "
        "a dependency of the app"
    )
    assert capsys.readouterr().out.splitlines()[1:-1] == [fault]


def test_a_page_with_no_package_file_above_it_is_not_judged(tmp_path: Path) -> None:
    page = File("a.svelte", "<script>\nimport { add16 } from '@odere-pro/ui-components-kit-icons';\n</script>\n")
    assert list(undeclared(tmp_path, page)) == []


def test_the_nearest_package_file_names_the_packages_of_a_page(app: Write) -> None:
    page = "<script>\nimport { add16 } from '@odere-pro/ui-components-kit-icons';\n</script>\n"
    own = '{"devDependencies": {"@odere-pro/ui-components-kit-icons": "1.0.0"}}'
    root = app({"package.json": "{}", "apps/shop/package.json": own, "apps/shop/src/a.svelte": page})
    assert audit.main(["--root", str(root)]) == 0


def test_a_css_file_is_checked_for_styles_only(run: Run) -> None:
    code, out = run(".a { color: #fff }\n.ui-card { opacity: 1 }\n", "a.css")
    assert (code, [line.split()[:2] for line in out]) == (1, [["SV-02", "a.css:1"], ["SV-04", "a.css:2"]])


def test_a_style_in_another_language_is_not_a_pass(run: Run) -> None:
    code, out = run('<style lang="scss">.a { color: #fff }</style>')
    assert (code, len(out)) == (1, 1)
    assert out[0].startswith("not read: a.svelte:")


def test_a_component_that_the_installed_version_does_not_have_is_not_offered(app: Write, capsys: Capture) -> None:
    root = app({"a.svelte": f"<progress /><textarea aria-label='x' />{PLAIN}"})
    (root / "node_modules").unlink()
    place = "node_modules/@odere-pro/ui-components-kit-svelte"
    index = "facts of version 1.0.0.\n\n| Card | A block. | `Card.md` |\n"
    app({f"{place}/package.json": '{"version": "1.0.0"}', f"{place}/dist/facts/index.md": index})
    assert audit.main(["--root", str(root)]) == 0
    assert capsys.readouterr().out.startswith("checked with the facts of @odere-pro/ui-components-kit-svelte 1.0.0\n")


def test_a_tab_is_a_plain_button_when_the_installed_version_has_no_tabs(app: Write, capsys: Capture) -> None:
    root = app({"a.svelte": "<button role='tab'>x</button>"})
    (root / "node_modules").unlink()
    place = "node_modules/@odere-pro/ui-components-kit-svelte"
    index = "facts of version 1.0.0.\n\n| Button | A button. | `Button.md` |\n"
    app({f"{place}/package.json": '{"version": "1.0.0"}', f"{place}/dist/facts/index.md": index})
    assert audit.main(["--root", str(root)]) == 1
    assert "<button> is plain HTML: use Button" in capsys.readouterr().out


def test_a_version_whose_field_holds_the_options_gets_the_field(app: Write, capsys: Capture) -> None:
    root = app({"a.svelte": "<select aria-label='x' />"})
    (root / "node_modules").unlink()
    place = "node_modules/@odere-pro/ui-components-kit-svelte"
    index = "facts of version 1.0.0.\n\n| Field | A field. | `Field.md` |\n"
    field = "# Field\n\n## Props\n\n| Prop | Type | Default |\n| --- | --- | --- |\n| `options` | `list` | optional |\n"
    facts = {f"{place}/dist/facts/index.md": index, f"{place}/dist/facts/Field.md": field}
    app({f"{place}/package.json": '{"version": "1.0.0"}', **facts})
    assert audit.main(["--root", str(root)]) == 1
    assert "<select> is plain HTML: use Field" in capsys.readouterr().out


def test_only_the_named_files_are_checked(app: Write, capsys: Capture) -> None:
    root = str(app({"a.svelte": "<button>x</button>", "src/b.svelte": "<p>x</p>"}))
    assert audit.main(["--root", root, "--file", "src/b.svelte"]) == 0
    assert audit.main(["--root", root, "--file", "a.svelte", "--file", f"{root}/src/b.svelte"]) == 1
    assert capsys.readouterr().out.splitlines()[-1] == "audit: 2 files, 1 finding, 0 not read"


def test_a_name_that_is_not_there_is_bad_input(app: Write, capsys: Capture) -> None:
    root = str(app({}))
    assert audit.main(["--root", root, "--file", "no.svelte"]) == 2
    assert audit.main(["--root", f"{root}/no"]) == 2
    assert capsys.readouterr().out == ""


def test_no_facts_is_not_a_pass(bare: Write, capsys: Capture) -> None:
    assert audit.main(["--root", str(bare({"a.svelte": "<p>x</p>"}))]) == 1
    assert "nothing is checked" in capsys.readouterr().out
