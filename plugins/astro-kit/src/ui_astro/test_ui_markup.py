from __future__ import annotations

import pytest

from ui_astro.imports import components, of_page, of_script, of_style
from ui_astro.markup import CODE, FLAG, SPREAD, TEXT, page

pytestmark = pytest.mark.req("AS-04")


def _names(text: str) -> list[str]:
    return [tag.name for tag in page(text).tags]


@pytest.mark.parametrize(
    ("text", "names"),
    [
        ("<p>It's</p><b>x</b>", ["p", "b"]),
        ("---\nconst a = '<table>';\n---\n<p>x</p>", ["p"]),
        ("---\nconst a = '<table>';\n---\n", []),
        ("<!-- <table> --><p>x</p>", ["p"]),
        ("{/* <table> */}<p>x</p>", ["p"]),
        ("{list.map((x) => <li>Don't {x}</li>)}<b>x</b>", ["li", "b"]),
        ("{'<table>'}{`<table>${`<dialog>`}`}<b>x</b>", ["b"]),
        ("{list.length < 3 && a<b}<i>x</i>", ["i"]),
        ("{(a as Array<string>).length}<i>x</i>", ["i"]),
        ("{text.replace(/['\"]/g, '')}<i>x</i>", ["i"]),
        ("{a ? <p>one<br></p> : <><i>two</i></>}<b>x</b>", ["p", "br", "i", "b"]),
        ("{list.map((x) => <li>open)}<b>x</b>", ["li", "b"]),
        ("<script>const a = '<table>';</script><b>x</b>", ["script", "b"]),
        ("<a href={go({ to: '>' })} title=\"a > b\">x</a><b>x</b>", ["a", "b"]),
        ("<p // note\n>x</p><b>x</b>", ["p", "b"]),
        ("a < b <", []),
        ("<p", ["p"]),
        ("", []),
    ],
)
def test_only_markup_gives_a_tag(text: str, names: list[str]) -> None:
    assert _names(text) == names


def test_each_kind_of_attribute_is_read() -> None:
    tag = page("<A a='1' b=\"2\" c={3} d e=5 {f} {...rest} class:list={['x']} g=`h` />").tags[0]
    assert [(item.name, item.value, item.kind) for item in tag.attributes] == [
        ("a", "1", TEXT),
        ("b", "2", TEXT),
        ("c", "3", CODE),
        ("d", "", FLAG),
        ("e", "5", TEXT),
        ("f", "f", CODE),
        ("", "...rest", SPREAD),
        ("class:list", "['x']", CODE),
        ("g", "`h`", CODE),
    ]
    assert tag.component and tag.spread


def test_a_tag_knows_its_parents_and_its_expression() -> None:
    text = "<label><b>x</b><input></label>{on && <i><input /></i>}"
    tags = page(text).tags
    assert [tag.parents for tag in tags if tag.name == "input"] == [("label",), ("i",)]
    assert [tag.branch for tag in tags if tag.name == "input"] == [None, text.index("{on")]


def test_the_imports_of_a_page_come_from_code_and_styles_only() -> None:
    text = (
        "---\n// import X from 'comment';\nimport A, { b } from '@odere-pro/ui-components-kit-astro/Button.astro';\n"
        "import type { T } from './types';\nimport './a.css';\n---\n"
        "import N from 'words';\n<script>\n  import { c } from 'core';\n</script>\n"
        "<style>\n  /* @import 'no.css'; */\n  @import url('b.css');\n</style>\n"
    )
    found = of_page(page(text))
    assert [item.path for item in found] == [
        "@odere-pro/ui-components-kit-astro/Button.astro",
        "./types",
        "./a.css",
        "core",
        "b.css",
    ]
    assert components(found) == {"A": "Button"}
    assert text[found[0].offset :].startswith("import A")


def test_a_file_with_no_import_gives_an_empty_list() -> None:
    assert of_script("") == []
    assert of_style("") == []
