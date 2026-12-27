from __future__ import annotations

import pytest

from ui_react.document import document
from ui_react.imports import components, of_script, of_style
from ui_react.markup import CODE, FLAG, SPREAD, TEXT, page

pytestmark = pytest.mark.req("RS-04")


def _names(text: str) -> list[str]:
    return [tag.name for tag in page(text).tags]


@pytest.mark.parametrize(
    ("text", "names"),
    [
        ("const a = <p>It's</p>;\nconst b = <b>x</b>;", ["p", "b"]),
        ("const a = '<table>';\nexport default () => <p>x</p>;", ["p"]),
        ("// <table>\n/* <hr /> */ const a = <p>{/* <table /> */}x</p>;", ["p"]),
        ("const a = list.map((x) => <li key={x.id}>Don't {x}</li>);", ["li"]),
        ("const a = `<table>${b}`;\nconst c = <b>x</b>;", ["b"]),
        ("const [a] = useState<string>();\nreturn <b>x</b>;", ["b"]),
        ("const f = <T,>(x: T) => x;\nconst g = <T extends object>(x: T) => <i>{x}</i>;", ["i"]),
        ("type F = <T>(x: T) => void;\nconst a = <i>x</i>;", ["i"]),
        ("if (a < b && c<d) x();\nreturn (\n  <i>x</i>\n);", ["i"]),
        ("return (\n  // the page\n  <i>x</i>\n);", ["i"]),
        ("const m = new Map<string, Array<Row>>();\nreturn on ? <i>x</i> : <b>y</b>;", ["i", "b"]),
        ("return <><p>one<br /></p>{on && <i>two</i>}</>;", ["p", "br", "i"]),
        ("return <p>{on && <i>It's {a}'s</i>} and it's {b}</p>;", ["p", "i"]),
        ("return <a href={go({ to: '>' })} title=\"a > b\">x</a>;", ["a"]),
        ("return <Select<string> name='a' />;", ["Select"]),
        ("return <ui.Button />;", ["ui.Button"]),
        ("return <p>a /* b */ // c <b>x</b></p>;", ["p", "b"]),
        ("return text.replace(/['\"]/g, '') + String(<i>x</i>);", ["i"]),
        ("return a < b", []),
        ("return <p", ["p"]),
        ("return <", []),
        ("", []),
    ],
)
def test_only_markup_gives_a_tag(text: str, names: list[str]) -> None:
    assert _names(text) == names


def test_each_kind_of_attribute_is_read() -> None:
    text = "<A a='1' b=\"2 {x}\" c={3} d e={'5'} f={`6`} g={`${f}`} {...rest} on:go={h} /* n */ i={<b />} />"
    tag = next(tag for tag in page(text).tags if tag.name == "A")
    assert [(item.name, item.value, item.kind, item.quoted, item.markup) for item in tag.attributes] == [
        ("a", "1", TEXT, True, False),
        ("b", "2 {x}", TEXT, True, False),
        ("c", "3", CODE, False, False),
        ("d", "", FLAG, False, False),
        ("e", "5", TEXT, False, False),
        ("f", "6", TEXT, False, False),
        ("g", "`${f}`", CODE, False, False),
        ("", "...rest", SPREAD, False, False),
        ("on:go", "h", CODE, False, False),
        ("i", "<b />", CODE, False, True),
    ]
    assert tag.component and tag.spread


@pytest.mark.parametrize(
    ("text", "classes"),
    [
        ("<p />", set()),
        ('<p className="a  b" />', {"a", "b"}),
        ('<p class="a" />', {"a"}),
        ("<p className={on ? 'a b' : 'c'} />", {"a", "b", "c"}),
        ("<p className={clsx({ a: on, 'b-c': !on })} />", {"a", "b-c"}),
        ("<p className={styles.blocks} />", {"blocks"}),
        ("<p className={`${styles.a} b`} />", {"${styles.a}", "b"}),
    ],
)
def test_a_class_is_a_text_a_module_or_a_call(text: str, classes: set[str]) -> None:
    assert page(text).tags[0].classes == classes


def test_a_tag_knows_its_parents_and_its_condition() -> None:
    text = "return <><label><b>x</b><input /></label>{on && <i><input /></i>}{(<input />)}</>;"
    tags = [tag for tag in page(text).tags if tag.name == "input"]
    assert [tag.parents for tag in tags] == [("label",), ("i",), ()]
    assert [tag.conditional for tag in tags] == [False, True, False]
    assert {tag.root for tag in tags} == {text.index("<>")}


def test_2_sides_of_a_choice_and_2_returns_are_not_1_page() -> None:
    text = "if (on) return <h1>a</h1>;\nreturn <p>{on ? <b>x</b> : <i>y</i>}</p>;"
    paths = {tag.name: tag.path for tag in page(text).tags}
    assert paths["h1"][0] != paths["p"][0]
    assert paths["b"][:1] == paths["i"][:1] == paths["p"]
    assert paths["b"] != paths["i"]


def test_the_content_of_a_prop_knows_its_component_and_its_prop() -> None:
    text = "return <Frame left={<><AppNav /></>} header={<p><b /></p>}><i>x</i></Frame>;"
    assert {tag.name: (tag.parents, tag.via, tag.conditional) for tag in page(text).tags} == {
        "Frame": ((), "children", False),
        "AppNav": (("Frame",), "left", False),
        "p": (("Frame",), "header", False),
        "b": (("Frame", "p"), "children", False),
        "i": (("Frame",), "children", False),
    }


@pytest.mark.parametrize(
    ("text", "filled"),
    [("<A />", False), ("<A></A>", False), ("<A>\n{/* x */}\n</A>", False), ("<A>x</A>", True), ("<A>{x}</A>", True)],
)
def test_content_between_the_tags_is_seen(text: str, filled: bool) -> None:
    assert page(text).tags[0].filled is filled


def test_a_style_element_gives_its_text() -> None:
    text = "return <><style>{`.a { top: 0 }`}</style><style>.b</style><style>{css}</style></>;"
    assert [text[slice(*tag.body)] for tag in page(text).blocks("style")] == [".a { top: 0 }", ".b", "{css}"]


def test_the_imports_of_a_file_come_from_its_code_only() -> None:
    text = (
        "import { c } from 'core';\n// import X from 'comment';\n"
        "import A, { b } from '@odere-pro/ui-components-kit-react/Button';\n"
        "import Icon from '@odere-pro/ui-components-kit-react/Icon';\n"
        "import type { T } from './types';\nimport './a.css';\n"
    )
    found = of_script(text)
    assert [item.path for item in found] == [
        "core",
        "@odere-pro/ui-components-kit-react/Button",
        "@odere-pro/ui-components-kit-react/Icon",
        "./types",
        "./a.css",
    ]
    assert components(found) == {"A": "Button"}
    assert text[found[1].offset :].startswith("import A")


def test_a_file_with_no_import_gives_an_empty_list() -> None:
    assert of_script("") == []
    assert of_style("") == []


def test_a_document_gives_its_html_element_and_its_scripts() -> None:
    text = "<!doctype html>\n<html lang='en' hidden>\n<script src='/a.ts'></script><script>go();</script></html>"
    found = document(text)
    assert [(tag.name, tag.offset) for tag in found.tags] == [
        ("html", text.index("<html")),
        ("script", text.index("<script")),
        ("script", text.rindex("<script")),
    ]
    assert [(item.name, item.value, item.kind) for item in found.tags[0].attributes] == [
        ("lang", "en", TEXT),
        ("hidden", "", FLAG),
    ]
    assert [text[slice(*tag.body)] for tag in found.blocks("script")] == ["go();"]
    assert document("").tags == []
