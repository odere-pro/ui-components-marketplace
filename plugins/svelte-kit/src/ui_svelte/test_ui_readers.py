from __future__ import annotations

import math
from pathlib import Path

import pytest

from ui_svelte.app import load, pages, theme_imports
from ui_svelte.catalog import catalog
from ui_svelte.colour import contrast, parse
from ui_svelte.colour_names import NAMES
from ui_svelte.conftest import Write, package
from ui_svelte.css import sheet, split
from ui_svelte.files import BadInput, Lines, plural, read, rel, tree
from ui_svelte.packages import find, fits
from ui_svelte.rule import at
from ui_svelte.scan import close, without_comments

pytestmark = pytest.mark.req("SS-04")


def test_the_tree_skips_builds_packages_and_dot_folders(bare: Write) -> None:
    names = (
        "src/a.svelte",
        "dist/b.svelte",
        "node_modules/c.svelte",
        ".svelte-kit/d.svelte",
        "src/e.ts",
        "src/x/f.svelte",
    )
    root = bare(dict.fromkeys(names, ""))
    assert [rel(root, path) for path in tree(root, (".svelte",))] == ["src/a.svelte", "src/x/f.svelte"]


def test_a_file_that_is_too_large_or_not_there_is_bad_input(bare: Write) -> None:
    root = bare({"a.css": "x" * 1_000_001, "b.css": "x" * 1_000_000})
    assert len(read(root / "b.css")) == 1_000_000
    for name in ("a.css", "no.css"):
        with pytest.raises(BadInput, match=name):
            read(root / name)


def test_a_line_starts_after_its_newline() -> None:
    lines = Lines("a\nb\n\nc")
    assert [lines.line(at) for at in range(6)] == [1, 1, 2, 2, 3, 4]
    assert Lines("").line(0) == 1
    assert [plural(count, "file") for count in (0, 1, 2)] == ["0 files", "1 file", "2 files"]


def test_the_nearest_package_wins(bare: Write) -> None:
    place = "node_modules/@odere-pro/ui-components-kit-css/package.json"
    root = bare({place: package("1.0.0"), f"apps/shop/{place}": package("2.0.0"), "apps/docs/a.svelte": ""})
    found = {name: find("@odere-pro/ui-components-kit-css", root / "apps" / name) for name in ("shop", "docs")}
    assert {name: item.version for name, item in found.items() if item} == {"shop": "2.0.0", "docs": "1.0.0"}


def test_a_package_file_that_is_not_an_object_is_no_package(bare: Write) -> None:
    root = bare({"node_modules/a/package.json": "[]", "node_modules/b/package.json": "{", "node_modules/c/x": ""})
    assert [find(name, root / "x") for name in "abc"] == [None, None, None]


def test_a_range_that_code_cannot_read_gives_no_answer() -> None:
    assert (fits("1.0.0", "workspace:*"), fits("1.0.0-beta.1", "^1.0.0"), fits("1.0.0-b", "1.0.0-b")) == (
        None,
        None,
        True,
    )


@pytest.mark.parametrize(
    ("text", "rest"),
    [
        ("(a, ')', b) c", " c"),
        ("{ `${ '}' }` } c", " c"),
        ("{ a /* } */ } c", " c"),
        ("{ a // }\n } c", " c"),
        ("{ /[}]/.test(a) } c", " c"),
        ("{ a / b } c", " c"),
        ("{ open", ""),
        ("{ `open", ""),
    ],
)
def test_a_bracket_closes_outside_strings_and_comments(text: str, rest: str) -> None:
    assert text[close(text, 0) :] == rest


def test_a_text_without_comments_keeps_its_length() -> None:
    text = "a = 'x // y'; // z\nb /* c\n */ = 1; /* open"
    clean = without_comments(text)
    assert (len(clean), clean.count("\n")) == (len(text), text.count("\n"))
    assert clean.split() == ["a", "=", "'x", "//", "y';", "b", "=", "1;"]


def test_a_nested_rule_gets_its_selectors_and_conditions() -> None:
    found = sheet("@layer app { .a { & .b, .c { color: red !important } @media print { top: 1px } } } @import 'x.css';")
    shown = [(item.name, item.value, item.important, item.scope.layer) for item in found.declarations]
    assert shown == [("color", "red", True, "app"), ("top", "1px", False, "app")]
    assert found.declarations[0].scope.selectors == (".a .b", ".a .c")
    assert found.declarations[1].scope.conditions == (("media", "print"),)
    assert [(item.name, item.text) for item in found.statements][-1] == ("import", "'x.css'")


def test_a_block_that_holds_no_style_rule_is_skipped() -> None:
    text = "@keyframes a { from { color: red } to { color: blue } } @font-face { src: url(a) } .b { color: green }"
    assert [item.value for item in sheet(text).declarations] == ["green"]
    assert [item.value for item in sheet(".a { color: red").declarations] == ["red"]


def test_a_list_splits_outside_brackets_and_strings() -> None:
    assert [part.strip() for part in split("a, rgb(1, 2, 3), 'x, y', d")] == ["a", "rgb(1, 2, 3)", "'x, y'", "d"]


def test_the_catalog_reads_the_installed_facts(app: Write) -> None:
    facts = catalog(app({}))
    assert facts is not None
    button, title = facts.get("Button"), facts.get("PageTitle")
    assert button is not None
    assert title is not None
    assert (facts.version, sorted(facts.brings_theme)) == ("0.4.0", ["DocLayout", "Frame"])
    assert (button.props["label"].required, button.props["variant"].choices) == (True, ("plain", "chip"))
    assert (title.writes_h1, button.writes_h1, facts.get("Pie")) == (True, False, None)


def test_each_file_of_an_app_gives_its_imports_with_a_place(app: Write) -> None:
    theme = "@odere-pro/ui-components-kit-css/theme.css"
    root = app(
        {
            "a.css": f'\n@import "{theme}";',
            "b.ts": f"import '{theme}';",
            "c.svelte": f"<script>\nimport '{theme}';\n</script>",
        }
    )
    files = load(root)
    assert [place.text() for place in theme_imports(files)] == ["a.css:2", "b.ts:1", "c.svelte:2"]
    assert [file.path for file in pages(files)] == ["c.svelte"]
    assert at("SV-01", files[0], 1, "x").text() == "SV-01 a.css:2 x"


def test_each_colour_name_is_a_colour() -> None:
    assert len(NAMES) == 148
    white = parse("white")
    assert white is not None
    for name in NAMES:
        colour = parse(name)
        assert colour is not None, name
        assert math.isfinite(contrast(colour, white)), name


def test_a_folder_with_no_file_gives_no_page(tmp_path: Path) -> None:
    assert load(tmp_path) == []
    assert catalog(tmp_path) is None
