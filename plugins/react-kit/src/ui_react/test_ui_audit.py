from __future__ import annotations

import re
from pathlib import Path

import pytest

from ui_react import audit
from ui_react.app import File, load
from ui_react.catalog import catalog
from ui_react.conftest import Run, Write
from ui_react.rules_markup import RULES as MARKUP_RULES
from ui_react.rules_package import undeclared
from ui_react.rules_style import RULES as STYLE_RULES

pytestmark = pytest.mark.req("RS-02")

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
IMPORTS = "".join(f"import {name} from '@odere-pro/ui-components-kit-react/{name}';\n" for name in NAMES)
IMPORTED = re.compile(r"@odere-pro/ui-components-kit-react/(?!Icon\b)(\w+)")
EXAMPLE = re.compile(r"```tsx\n(.*?)```", re.S)
ICONS = "import { add16 } from '@odere-pro/ui-components-kit-icons';\n"
PACKAGE = "node_modules/@odere-pro/ui-components-kit-react"


def _page(body: str) -> str:
    return f"{IMPORTS}export default () => (\n<>{body}</>\n);\n"


@pytest.fixture
def run(app: Write, capsys: Capture) -> Run:
    def _run(body: str, name: str = "a.tsx") -> tuple[int, list[str]]:
        code = audit.main(["--root", str(app({name: _page(body) if name.endswith(".tsx") else body}))])
        return code, capsys.readouterr().out.splitlines()[1:-1]

    return _run


HITS = {
    "RK-01": [
        "<button>Save</button>",
        "{list.map((x) => <button key={x}>Don't {x}</button>)}",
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
        '<div id="a" popover="auto">x</div>',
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
        '<Card title="a" actions={<button>x</button>} />',
    ],
    "RK-02": [
        "<style>{`.a { color: #fff }`}</style>",
        "<p style={{ color: 'red' }}>x</p>",
        "<p style={{ backgroundColor: look, borderColor: '#fff' }}>x</p>",
        '<p style={{ border: "1px solid rgb(0 0 0 / 10%)" }}>x</p>',
    ],
    "RK-03": [
        "<p style={{ padding: 12 }}>x</p>",
        "<p style={{ margin: '0 auto 1rem' }}>x</p>",
        "<p style={{ gap: `calc(var(--ui-space-1) + 4px)` }}>x</p>",
        "<p style={{ display: 'grid', fontSize: '14px' }}>x</p>",
        "<p style={{ borderTopLeftRadius: 4 }}>x</p>",
    ],
    "RK-04": [
        "<style>{`.ui-button { opacity: 1 }`}</style>",
        '<span className="x ui-button">x</span>',
        "<span className={on ? 'ui-button' : ''}>x</span>",
        "<span className={clsx({ 'ui-button': on })}>x</span>",
        '<span class="ui-doc-layout">x</span>',
    ],
    "RK-05": [
        "<h1>a</h1><h1>b</h1>",
        "<h2>a</h2><h4>b</h4>",
        "<h2>a</h2>{on && <h4>b</h4>}",
        "{list.map((x) => <li key={x}><h2>a</h2><h4>b</h4></li>)}",
        '<h1>a</h1><Card title="b" />',
        '<h1>a</h1><Card title="b" level={4} />',
        '<DocLayout title="a" leftLabel="b"><h1>c</h1></DocLayout>',
        '<PageTitle title="a" /><Part id="a" number="1" kicker="b" title="c" />',
        '<PageTitle title="a" /><Markdown text="# b" texts={t} />',
        '<PageTitle title="a" /><Markdown text="# b" texts={t} omitTitle={false} />',
    ],
    "RK-06": [
        '<input type="color" name="a" />',
        '<label htmlFor="b">B</label><input type="color" id="a" />',
        '<input type="color" aria-label="" />',
        '<img src="a.png" />',
    ],
    "RK-07": [
        '<Button label="a" seal /><Button label="b" seal={true} />',
        '<Button label="a" seal /><EmptyState title="a" text="b" buttonLabel="c" seal />',
    ],
    "RK-08": [
        "<Button />",
        '<Button label="a" variant="primary" />',
        "<Button label=\"a\" variant={'primary'} />",
        '<Field label="a" name="b" options={list} />',
        '<Field label="a" name="b" placeholder="c" />',
        '<Field label="a" name="b" autoComplete="email" />',
        '<Field label="a" name="b" popoverTarget="c" />',
    ],
}
IMPORT_FAULTS = {
    "import Pie from '@odere-pro/ui-components-kit-react/PieChart';": "PieChart is not a component",
    "import Pie from '@odere-pro/ui-components-kit-react/Button.js';": "Button.js is not a component",
    "import { Button as B } from '@odere-pro/ui-components-kit-react';": "import Button from",
}
PLAIN = "<select aria-label='x' /><hr /><details /><kbd>x</kbd><p role='tablist' />"
MISSES = [
    "{/* <button>x</button> <table></table> */}",
    "<p>{'<button>'}</p>",
    '<svg><figure>x</figure></svg><input type="hidden" /><input aria-label="q" type="color" />',
    "<input {...rest} /><input aria-label='q' type={kind} />",
    "<p style={{ '--ui-color-page': '#fff', '--own': '#000' }}>x</p>",
    "<p style={{ color: 'var(--ui-color-text)', background: 'transparent', borderColor: 'currentColor' }}>x</p>",
    "<p style={{ color: 'var(--red)', background: \"url('white.png')\" }}>x</p>",
    "<p style={{ border: '1px solid', width: 340, margin: -1, padding: '0 2em', gap: 'var(--ui-space-4)' }}>x</p>",
    "<p style={{ flexGrow: 1, zIndex: 20, padding: 0 }}>x</p><p style={look}>x</p>",
    "<style>{`@media print { .a { color: #000; padding: 12px } }`}</style>",
    '<span className="ui-shell gui-button">x</span><Button label="a" className="ui-button" />',
    "{a ? <h1>a</h1> : <h1>b</h1>}",
    "<h2>a</h2><h3>b</h3><h2>c</h2>",
    "{a ? <h3>a</h3> : <h5>b</h5>}",
    "{a ? <div>{b ? <h3>a</h3> : <h5>b</h5>}</div> : null}",
    "<h2>a</h2><Own /><h4>b</h4>",
    "<h3>a</h3>",
    '<h1>a</h1><Section id="b" title="b" /><Card title="c" />',
    '<h1>a</h1><Card title="b" level={level} /><h4>c</h4>',
    '<h1>a</h1><Card title="b" text="x" level={2} />',
    '<DocLayout title="a" leftLabel="b"><Part id="a" number="1" kicker="b" title="c" level={2} /></DocLayout>',
    '<label>a <input type="color" /></label><label htmlFor="a">a</label><input type="color" id="a" />',
    '<input type="color" id={id} /><input type="color" {...rest} /><input type="color" aria-labelledby="x" />',
    '<Own><input type="color" /></Own><img alt="" /><img {...rest} />',
    '<form><button type="submit" hidden /></form><button role="menuitem">x</button><Own popover role="menu" />',
    "<ul><li><a href='/a/'>a</a></li></ul><fieldset><legend>a</legend></fieldset><p role={role}>x</p>",
    '<button role="tab">x</button><section role="tabpanel">x</section><Own role="tablist" /><summary>x</summary>',
    '<nav aria-label="Main"><a href="/a/">a</a></nav><nav aria-label={path}>x</nav><nav>x</nav>',
    '<li role="separator" /><div role="separator" tabIndex={0} aria-valuenow="4" /><Own role="dialog" />',
    '<DocLayout title="a" leftLabel="b"><Markdown text="# b" texts={t} omitTitle /></DocLayout>',
    '<PageTitle title="a" /><Markdown text="# b" texts={t} omitTitle={shown} /><h2>c</h2>',
    "<p>{'<details>'}</p>{/* <kbd>x</kbd> */}",
    '<Button label="a" seal /><Button label="b" seal={false} />',
    '{a ? <Button label="a" seal /> : <Button label="b" seal />}',
    '<Button {...rest} /><Button label="a" onClick={go} data-x="1" className={clsx("a", on && "b")} ref={note} />',
    '<Button label={label} variant={look} key="a" tabIndex={0} /><Field label="a" name="b" type="email" />',
    '<Button label="a" popoverTarget="b" formNoValidate autoFocus suppressHydrationWarning />',
    "<Own onClick={go} variant='x' options={list} />",
    '<Button label="a" name="b" value="c" type="button" title="d" disabled size="1" role="tab" />',
    '<input type="color" id={`${uid}-a`} /><label htmlFor={`${uid}-a`}>a</label>',
    '{levels.map((level) => <Card key={level} title="a" text="b" level={level} />)}',
]


@pytest.mark.parametrize(("rule", "body"), [(rule, body) for rule, bodies in HITS.items() for body in bodies])
def test_each_fault_gives_its_rule_and_its_line(run: Run, rule: str, body: str) -> None:
    code, out = run(f"\n{body}")
    assert code == 1
    assert {line.split()[0] for line in out} == {rule}
    assert out[-1].split()[1] == f"a.tsx:{len(NAMES) + 3}"


@pytest.mark.parametrize(("line", "advice"), IMPORT_FAULTS.items())
def test_a_wrong_import_is_a_fault(app: Write, capsys: Capture, line: str, advice: str) -> None:
    good = "import Icon from '@odere-pro/ui-components-kit-react/Icon';\n"
    assert audit.main(["--root", str(app({"a.tsx": f"{good}{line}\n"}))]) == 1
    out = capsys.readouterr().out.splitlines()[1:-1]
    assert [text.split()[:2] for text in out] == [["RK-08", "a.tsx:2"]]
    assert advice in out[0]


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


def test_a_prop_of_html_gets_the_name_of_the_component(run: Run) -> None:
    _, out = run('<Field label="a" name="b" autoComplete="email" />')
    assert out[0].endswith("<Field> has the prop autoComplete, and Field does not know it: write autocomplete")


def test_a_class_of_html_takes_the_style_of_a_component_away(run: Run) -> None:
    code, out = run('<><p class="wide">a</p><Button label="a" class="wide" /></>')
    assert (code, len(out)) == (1, 1)
    assert out[0].endswith("<Button> has the prop class, and it takes the style of Button away: write className")


@pytest.mark.parametrize("body", MISSES)
def test_a_near_miss_gives_no_finding(run: Run, body: str) -> None:
    assert run(body) == (0, [])


def test_2_returns_of_a_file_are_not_1_page(app: Write) -> None:
    page = (
        f"{IMPORTS}export default function Page() {{\n"
        '  if (failed) return <><h1>a</h1><Button label="a" seal /></>;\n'
        '  return <><h1>b</h1><h2>c</h2><Button label="b" seal /></>;\n}\n'
    )
    assert audit.main(["--root", str(app({"a.tsx": page}))]) == 0


def test_each_rule_finds_a_fault_in_the_table(app: Write) -> None:
    bodies = {f"{rule}-{n}.tsx": _page(body) for rule in HITS for n, body in enumerate(HITS[rule])}
    root = app({**bodies, "z.tsx": "\n".join(IMPORT_FAULTS)})
    facts, files = catalog(root), load(root)
    assert facts is not None
    for rule in (*MARKUP_RULES, *STYLE_RULES):
        assert any(list(rule(file, facts)) for file in files), rule.__name__


def test_the_faults_of_the_sample_app(fixtures: Path, capsys: Capture) -> None:
    assert audit.main([str(fixtures / "shop-faults")]) == 1
    found = [line.split()[0:2] for line in capsys.readouterr().out.splitlines()[1:-1]]
    assert sorted({rule for rule, _ in found}) == [f"RK-0{n}" for n in range(1, 9)] + ["RK-13"]
    assert len(found) == 11


def test_the_clean_app_has_no_finding(fixtures: Path, capsys: Capture) -> None:
    assert audit.main(["--root", str(fixtures / "shop-clean")]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "audit: 6 files, 0 findings, 0 not read"


def test_the_examples_of_the_facts_give_no_finding(app: Write, fixtures: Path, capsys: Capture) -> None:
    folder = fixtures / PACKAGE / "dist/facts"
    names = {path.stem for path in folder.glob("*.md")}
    pages = {
        f"src/{path.stem}.tsx": text
        for path in folder.rglob("*.md")
        for text in EXAMPLE.findall(path.read_text(encoding="utf-8"))
        if set(IMPORTED.findall(text)) <= names
    }
    assert len(pages) > 60
    code = audit.main(["--root", str(app(pages))])
    assert (code, capsys.readouterr().out.splitlines()[1:-1]) == (0, [])


def test_an_import_of_a_package_that_the_app_does_not_name_is_a_fault(app: Write, capsys: Capture) -> None:
    root = app(
        {
            "package.json": '{"dependencies": {"@odere-pro/ui-components-kit-css": "1.0.0"}}',
            "src/a.tsx": f"{ICONS}import '@odere-pro/ui-components-kit-css/theme.css';\n",
            "src/b.css": "",
        }
    )
    assert audit.main(["--root", str(root)]) == 1
    fault = (
        "RK-09 src/a.tsx:1 @odere-pro/ui-components-kit-icons is not in package.json: add it as a dependency of the app"
    )
    assert capsys.readouterr().out.splitlines()[1:-1] == [fault]


def test_a_page_with_no_package_file_above_it_is_not_judged(tmp_path: Path) -> None:
    assert list(undeclared(tmp_path, File("a.tsx", ICONS))) == []


def test_the_nearest_package_file_names_the_packages_of_a_page(app: Write) -> None:
    own = '{"devDependencies": {"@odere-pro/ui-components-kit-icons": "1.0.0"}}'
    root = app({"package.json": "{}", "apps/shop/package.json": own, "apps/shop/src/a.tsx": ICONS})
    assert audit.main(["--root", str(root)]) == 0


def test_a_css_file_is_checked_for_styles_only(run: Run) -> None:
    code, out = run(".a { color: #fff }\n.ui-card { opacity: 1 }\n", "a.css")
    assert (code, [line.split()[:2] for line in out]) == (1, [["RK-02", "a.css:1"], ["RK-04", "a.css:2"]])


def test_a_style_in_another_language_is_not_a_pass(app: Write, capsys: Capture) -> None:
    root = str(app({"a.tsx": "", "src/a.module.scss": ".a { color: #fff }"}))
    assert audit.main(["--root", root]) == 1
    assert capsys.readouterr().out.splitlines()[1:] == [
        "not read: src/a.module.scss is not CSS",
        "audit: 1 file, 0 findings, 1 not read",
    ]
    assert audit.main(["--root", root, "--file", "a.tsx"]) == 0


def test_a_component_that_the_installed_version_does_not_have_is_not_offered(app: Write, capsys: Capture) -> None:
    root = app({"a.tsx": _page(f"<progress /><textarea aria-label='x' />{PLAIN}")})
    (root / "a.tsx").write_text((root / "a.tsx").read_text().removeprefix(IMPORTS))
    (root / "node_modules").unlink()
    index = "facts of version 1.0.0.\n\n| Card | A block. | `Card.md` |\n"
    app({f"{PACKAGE}/package.json": '{"version": "1.0.0"}', f"{PACKAGE}/dist/facts/index.md": index})
    assert audit.main(["--root", str(root)]) == 0
    assert capsys.readouterr().out.startswith("checked with the facts of @odere-pro/ui-components-kit-react 1.0.0\n")


def test_a_tab_is_a_plain_button_when_the_installed_version_has_no_tabs(app: Write, capsys: Capture) -> None:
    root = app({"a.tsx": "export const A = () => <button role='tab'>x</button>;\n"})
    (root / "node_modules").unlink()
    place = "node_modules/@odere-pro/ui-components-kit-react"
    index = "facts of version 1.0.0.\n\n| Button | A button. | `Button.md` |\n"
    app({f"{place}/package.json": '{"version": "1.0.0"}', f"{place}/dist/facts/index.md": index})
    assert audit.main(["--root", str(root)]) == 1
    assert "<button> is plain HTML: use Button" in capsys.readouterr().out


def test_a_version_whose_field_holds_the_options_gets_the_field(app: Write, capsys: Capture) -> None:
    root = app({"a.tsx": "export default () => <select aria-label='x' />;\n"})
    (root / "node_modules").unlink()
    index = "facts of version 1.0.0.\n\n| Field | A field. | `Field.md` |\n"
    field = "# Field\n\n## Props\n\n| Prop | Type | Default |\n| --- | --- | --- |\n| `options` | `list` | optional |\n"
    facts = {f"{PACKAGE}/dist/facts/index.md": index, f"{PACKAGE}/dist/facts/Field.md": field}
    app({f"{PACKAGE}/package.json": '{"version": "1.0.0"}', **facts})
    assert audit.main(["--root", str(root)]) == 1
    assert "<select> is plain HTML: use Field" in capsys.readouterr().out


def test_only_the_named_files_are_checked(app: Write, capsys: Capture) -> None:
    root = str(app({"a.tsx": _page("<button>x</button>"), "src/b.tsx": _page("<p>x</p>")}))
    assert audit.main(["--root", root, "--file", "src/b.tsx"]) == 0
    assert audit.main(["--root", root, "--file", "a.tsx", "--file", f"{root}/src/b.tsx"]) == 1
    assert capsys.readouterr().out.splitlines()[-1] == "audit: 2 files, 1 finding, 0 not read"


def test_a_name_that_is_not_there_is_bad_input(app: Write, capsys: Capture) -> None:
    root = str(app({}))
    assert audit.main(["--root", root, "--file", "no.tsx"]) == 2
    assert audit.main(["--root", f"{root}/no"]) == 2
    assert capsys.readouterr().out == ""


def test_no_facts_is_not_a_pass(bare: Write, capsys: Capture) -> None:
    assert audit.main(["--root", str(bare({"a.tsx": ""}))]) == 1
    assert "nothing is checked" in capsys.readouterr().out
