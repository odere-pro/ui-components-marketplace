from __future__ import annotations

import pytest

from ui_svelte.imports import components, of_page, of_script, of_style
from ui_svelte.markup import CODE, FLAG, SPREAD, TEXT, page

pytestmark = pytest.mark.req("SS-04")


def _names(text: str) -> list[str]:
    return [tag.name for tag in page(text).tags]


@pytest.mark.parametrize(
    ("text", "names"),
    [
        ("<p>It's</p><b>x</b>", ["p", "b"]),
        ("<script>\nconst a = '<table>';\n</script>\n<p>x</p>", ["script", "p"]),
        ("<!-- <table> --><p>x</p>", ["p"]),
        ("{#each list as x (x.id)}<li>Don't {x}</li>{/each}<b>x</b>", ["li", "b"]),
        ("{'<table>'}{`<table>${`<dialog>`}`}<b>x</b>", ["b"]),
        ("{@html `<table>`}{@const a = '<hr>'}<b>x</b>", ["b"]),
        ("{list.length < 3 && a<b}<i>x</i>", ["i"]),
        ("{(a as Array<string>).length}<i>x</i>", ["i"]),
        ("{text.replace(/['\"]/g, '')}<i>x</i>", ["i"]),
        ("{#if a}<p>one<br></p>{:else}<i>two</i>{/if}<b>x</b>", ["p", "br", "i", "b"]),
        ("{#if a}<li>open{/if}<b>x</b>/<i>x</i>", ["li", "b", "i"]),
        ("{/if}</p>{:else}<b>x</b>", ["b"]),
        ("<a href={go({ to: '>' })} title=\"a > b\">x</a><b>x</b>", ["a", "b"]),
        ('<a class="x {on ? "a > b" : \'\'}">x</a><b>x</b>', ["a", "b"]),
        ("<svelte:head><title>x</title></svelte:head><ui.Button />", ["svelte:head", "title", "ui.Button"]),
        ("a < b <", []),
        ("<p", ["p"]),
        ("<!-- open", []),
        ("", []),
    ],
)
def test_only_markup_gives_a_tag(text: str, names: list[str]) -> None:
    assert _names(text) == names


def test_each_kind_of_attribute_is_read() -> None:
    text = "<A a='1' b=\"2 {x}\" c={3} d e=5 {f} {...rest} on:go={h} {@attach note} /* n */ />"
    tag = page(text).tags[0]
    assert [(item.name, item.value, item.kind, item.quoted) for item in tag.attributes] == [
        ("a", "1", TEXT, True),
        ("b", "2 {x}", CODE, True),
        ("c", "3", CODE, False),
        ("d", "", FLAG, False),
        ("e", "5", TEXT, False),
        ("f", "f", CODE, False),
        ("", "...rest", SPREAD, False),
        ("on:go", "h", CODE, False),
        ("@attach", "@attach note", CODE, False),
    ]
    assert tag.component and tag.spread


@pytest.mark.parametrize(
    ("text", "classes"),
    [
        ("<p>", set()),
        ('<p class="a  b">', {"a", "b"}),
        ("<p class={['a b', on && 'c']}>", {"a", "b", "c"}),
        ("<p class={{ a: on, 'b-c': !on, d }}>", {"a", "b-c", "d"}),
    ],
)
def test_a_class_is_a_text_a_list_or_an_object(text: str, classes: set[str]) -> None:
    assert page(text).tags[0].classes == classes


def test_a_tag_knows_its_parents_and_its_block() -> None:
    text = "<label><b>x</b><input></label>{#if on}<i><input /></i>{/if}<input />"
    tags = [tag for tag in page(text).tags if tag.name == "input"]
    assert [tag.parents for tag in tags] == [("label",), ("i",), ()]
    assert [tag.branch for tag in tags] == [None, text.index("{#if"), None]


def test_a_snippet_knows_its_component_and_is_no_condition() -> None:
    text = "<Frame>{#snippet left()}<b>x</b>{/snippet}<i>x</i></Frame>{#snippet row(x)}<u>x</u>{/snippet}"
    found = page(text)
    assert [(item.name, item.offset, item.parent) for item in found.snippets] == [
        ("left", text.index("{#snippet left"), "Frame"),
        ("row", text.index("{#snippet row"), ""),
    ]
    assert {tag.name: (tag.parents, tag.branch) for tag in found.tags} == {
        "Frame": ((), None),
        "b": (("Frame",), None),
        "i": (("Frame",), None),
        "u": ((), None),
    }


def test_the_imports_of_a_page_come_from_code_and_styles_only() -> None:
    text = (
        "<script module>\n  import { c } from 'core';\n</script>\n"
        "<script lang='ts'>\n// import X from 'comment';\n"
        "import A, { b } from '@odere-pro/ui-components-kit-svelte/Button.svelte';\n"
        "import type { T } from './types';\nimport './a.css';\n</script>\n"
        "import N from 'words';\n"
        "<style>\n  /* @import 'no.css'; */\n  @import url('b.css');\n</style>\n"
    )
    found = of_page(page(text))
    assert [item.path for item in found] == [
        "core",
        "@odere-pro/ui-components-kit-svelte/Button.svelte",
        "./types",
        "./a.css",
        "b.css",
    ]
    assert components(found) == {"A": "Button"}
    assert text[found[1].offset :].startswith("import A")


def test_a_file_with_no_import_gives_an_empty_list() -> None:
    assert of_script("") == []
    assert of_style("") == []
