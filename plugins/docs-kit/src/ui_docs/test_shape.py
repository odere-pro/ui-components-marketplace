from __future__ import annotations

import random
import shutil
from pathlib import Path

import pytest

from ui_docs import cli as docs
from ui_docs import shape_css, shape_foot, shape_rules, site, spec_file
from ui_docs.shape import Shell

pytestmark = pytest.mark.req("DK-05")

Capture = pytest.CaptureFixture[str]
HOME = "web/dist/index.html"
SPEC = "web/live-docs.toml"
CODE = "https://github.com/example/store-orders"
OWNER = "https://example.com/owner"
NAME = '<span class="ui-visually-hidden">Dark mode</span>'
MODE = (
    '<span class="live-docs-mode" data-ui-mode>\n<button class="ui-button" type="button" data-variant="plain"'
    ' data-icon-alone aria-pressed="true" hidden><svg data-icon="moon" aria-hidden="true"></svg>'
    f'<svg data-icon="sun" aria-hidden="true"></svg>{NAME}</button></span>'
)
SWITCH = (
    '<span class="ui-mode-switch" data-ui-mode>\n<button class="ui-button" type="button" data-variant="plain"'
    ' aria-pressed="true" aria-keyshortcuts="T" hidden>Dark mode</button></span>'
)
KICKER = '<p class="ui-kicker live-docs-name">Store orders</p>'
END = f"{NAME}</button></span></div></div></aside>"
ICON = (
    '<button class="mode" type="button" aria-label="Dark mode" aria-pressed="false">'
    '<svg aria-hidden="true"></svg></button>'
)
PART_END = (
    '<nav class="ui-part-end" data-part="root"><a class="ui-link" href="#idea" data-part="{}">Go</a></nav></section>'
)
COMMAND = (
    '<code class="ui-inline-command" data-part="root" data-ui-inline-command data-done="Copied">'
    '<span class="ui-visually-hidden" hidden>Copy </span><code data-part="command">make test</code>'
    '<span data-part="icon" aria-hidden="true"><svg aria-hidden="true"></svg></span>'
    '<span data-part="result"></span></code>'
)
OPENER = (
    '<button class="ui-button live-docs-search-again" type="button" data-variant="plain"'
    ' data-ui-search-open="docs-search"'
)
THREAD = "1 Idea and results, 2 How it works, 3 Architecture, 4 Documentation, 5 FAQ"
EDITS = [
    (" data-ui-side-controls", "", "SH-01 index.html:13 the Frame has no sideControls"),
    (" data-ui-right-wide-only", "", "SH-01 index.html:13 the Frame has no rightWideOnly"),
    ('class="ui-frame"', 'class="frame"', "SH-01 index.html:1 the home page has no Frame of the kit"),
    (
        'data-slot="left"',
        'data-slot="start"',
        "SH-01 index.html:13 the Frame has no left column, and the page needs 2 side columns",
    ),
    (
        'title="Documentation">Documentation<',
        'title="Reference">Reference<',
        "SH-02 index.html:23 the PartNav has 1 Idea and results, 2 How it works, 3 Architecture, 4 Reference, 5 FAQ,"
        f" and the spec has {THREAD}",
    ),
    (
        'href="#docs" title',
        'href="#reference" title',
        "SH-02 index.html:26 the link 4 of the PartNav goes to #reference, and its part is #docs",
    ),
    (
        'id="architecture" tabindex="-1" data-part="3"',
        'id="architecture" tabindex="-1" data-part="4"',
        "SH-02 index.html:60 the page has the parts 1 #idea, 2 #how-it-works, 4 #architecture, 4 #docs, 5 #faq,"
        " and the spec has",
    ),
    (
        '<span data-part="number">3.</span>',
        '<span data-part="number">4.</span>',
        'SH-02 index.html:116 the title of the part 3 shows the number "4."',
    ),
    (
        'title="1.2 The results of the last run">1.2 The',
        'title="1.2 The results of the last run">1.3 The',
        'SH-02 index.html:268 the Toc shows "1.3 The results of the last run", and its section has the number "1.2"',
    ),
    (
        '<li><a class="ui-link" href="#run" title="2.1 Run it">2.1 Run it</a></li>',
        '<li><a class="ui-link" href="#parts" title="3.1 The parts">3.1 The parts of the service</a></li>',
        "SH-02 index.html:271 the Toc of the part 2 has the link #parts, and that section is in another part",
    ),
    (
        '<section class="ui-section" id="documents"',
        '<section class="ui-section" id="files"',
        'SH-02 index.html:129 the section "documents" of the spec is not in the part 4',
    ),
    (
        ' data-variant="dotted" data-ui-progress',
        ' data-variant="line" data-ui-progress',
        "SH-03 index.html:29 the ProgressBar is not the dotted variant",
    ),
    (
        'class="ui-disclosure ui-part-menu"',
        'class="ui-disclosure"',
        "SH-04 index.html:60 the part 1 has 0 PartMenu elements, and it needs 1",
    ),
    ('data-toc="2"', 'data-toc="1"', "SH-04 index.html:60 the part 1 has 2 Toc elements, and it needs 1"),
    ('data-toc="5"', 'data-toc="6"', 'SH-04 index.html:280 a Toc has the part "6", and the page has no such part'),
    ('class="ui-page-title"', 'class="title"', "SH-05 index.html:37 the page has no PageTitle before the first part"),
    (
        KICKER,
        f"{KICKER}<h1>Docs</h1>",
        "SH-05 index.html:18 an h1 is outside the PageTitle, and the landing has the only h1",
    ),
    (
        "</section>\n<section",
        PART_END.format("next") + "\n<section",
        "SH-07 index.html:74 a link goes to the next part, and the thread has no previous and no next link",
    ),
    (
        "</section>\n<section",
        PART_END.format("previous") + "\n<section",
        "SH-07 index.html:74 a link goes to the previous part, and the thread has no previous and no next link",
    ),
    (
        '<p data-part="text">See each result of the last run.</p></header><a class="ui-link" href="#results">',
        '<p data-part="text">See each result of the last run.</p></header>'
        '<a class="ui-link" rel="next" href="#results">',
        "SH-07 index.html:59 a link goes to the next part, and the thread has no previous and no next link",
    ),
    (MODE, "", "SH-09 index.html:16 the left column has no mode control"),
    (
        MODE,
        SWITCH,
        'SH-09 index.html:34 the mode control shows the text "Dark mode":'
        " show an icon only, and keep the text as the name for a screen reader",
    ),
    (NAME, "", "SH-09 index.html:34 the mode control has no name for a screen reader"),
    (
        KICKER,
        f"{KICKER}{MODE}",
        "SH-09 index.html:18 the left column has the order mode, list, progress, link, mode,"
        " and it needs the part list, the progress, the links, the mode",
    ),
    (
        END,
        END.replace("</div></div></aside>", "</div><p>More</p></div></aside>"),
        "SH-09 index.html:35 an element is after the foot of the left column, and the foot is last",
    ),
    (
        f'href="{OWNER}"',
        'href="https://example.com/other"',
        f"SH-09 index.html:16 the left column has no link to {OWNER} of the spec",
    ),
    (
        f'<th scope="row" data-short>{COMMAND}',
        '<th scope="row" data-short><code>make test</code>',
        'SH-10 index.html:172 the command row "make test" has no InlineCommand in its first cell',
    ),
    (" data-ui-search-dialog", "", "SH-11 index.html:37 the page has no SearchDialog"),
    (
        '<p class="ui-kicker live-docs-name">Store orders</p>\n',
        "",
        'SH-09 index.html:16 the left column does not show the name of the site "Store orders"',
    ),
    (
        ' live-docs-search" type="button" data-variant="plain" data-ui-search-open="docs-search"',
        ' live-docs-search" type="button" data-variant="plain"',
        "SH-11 index.html:16 no search opener is in the left column",
    ),
    (
        OPENER,
        OPENER.replace(' data-ui-search-open="docs-search"', ""),
        "SH-11 index.html:16 no search opener is outside the left column",
    ),
    (
        '<div class="ui-copy-button" data-ui-copy>',
        "<div>",
        "SH-12 index.html:110 a code block has no copy control: put it in a CopyButton",
    ),
    (
        "<p>Press a command to copy it.",
        '<button aria-controls="ui-frame-left-d">Menu</button><p>Press a command to copy it.',
        "SH-14 index.html:142 a control of a side column is not the toggle that the Frame draws",
    ),
]
STYLES = [
    (
        ".ui-button {\n  margin: 0;\n}\n",
        "SH-13 src/styles/site.css:1 the selector .ui-button changes a part of the kit",
    ),
    (
        ".side a,\n.side .ui-link:hover {\n  margin: 0;\n}\n",
        "SH-13 src/styles/site.css:1 the selector .side a, .side .ui-link:hover changes a part of the kit",
    ),
    (".side {\n  color: #333;\n}\n", "SH-13 src/styles/site.css:2 the colour #333 is fixed: use a --ui- variable"),
    (
        ".side {\n  margin: 0;\n  background: rgb(0 0 0 / 50%);\n}\n",
        "SH-13 src/styles/site.css:3 the colour rgb( is fixed: use a --ui- variable",
    ),
    (
        ".side {\n  font-size: 14px;\n}\n",
        "SH-13 src/styles/site.css:2 the font size 14px is fixed: use a --ui- variable",
    ),
]
RIGHT = """/* #333 in a comment is no colour */
:root {
  --ui-accent: #0055aa;
}
.live-docs-foot {
  margin-block-start: auto;
  color: var(--ui-text-weak);
  font-size: var(--ui-text-small);
  background: color-mix(in oklab, var(--ui-surface) 80%, transparent);
}
[data-part='left-toggle'] svg {
  fill: currentColor;
}
"""


def _site(fixtures: Path, to: Path, *edits: tuple[str, str], name: str = "docs-orders", page: str = HOME) -> Path:
    root = to / name
    shutil.copytree(fixtures / name, root)
    text = (root / page).read_text(encoding="utf-8")
    for old, new in edits:
        assert old in text, old
        text = text.replace(old, new, 1)
    (root / page).write_text(text, encoding="utf-8")
    return root


def _check(root: Path, capsys: Capture, spec: bool = True) -> tuple[int, list[str]]:
    more = ["--spec", str(root / SPEC)] if spec else []
    code = docs.main(["check", "--site", str(root / "web/dist"), "--base", "/store-orders", *more])
    return code, capsys.readouterr().out.splitlines()


def _shape(out: list[str]) -> list[str]:
    return [line for line in out if line.startswith("SH-")]


def test_a_site_with_the_right_shape_has_no_finding(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    code, out = _check(_site(fixtures, tmp_path), capsys)
    assert out == [
        "not checked: LD-28, because --data is not given",
        "not checked: LD-30, because --root is not given",
        "docs check: 3 pages, 0 findings, 2 checks not run",
    ]
    assert code == 0


def test_the_shape_is_not_checked_with_no_spec_and_the_output_says_so(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    code, out = _check(_site(fixtures, tmp_path, name="docs-shape-faults"), capsys, spec=False)
    assert code == 1
    assert "not checked: SH-01 to SH-14, because --spec is not given" in out
    assert _shape(out) == []
    assert out[-1].endswith("3 checks not run")


def test_a_spec_with_a_fault_stops_the_shape_checks(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    root = _site(fixtures, tmp_path, ('kind = "idea"', 'kind = "results"'), page=SPEC)
    code, out = _check(root, capsys)
    assert "not checked: SH-01 to SH-14, because the spec has a finding: run the command spec" in out
    assert code == 1


@pytest.mark.parametrize(("old", "new", "wanted"), EDITS)
def test_each_fault_of_the_shape_has_a_finding_with_its_line(
    old: str, new: str, wanted: str, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    code, out = _check(_site(fixtures, tmp_path, (old, new)), capsys)
    assert code == 1
    assert [line for line in _shape(out) if line.startswith(wanted)], _shape(out)


def test_the_site_of_the_fixture_with_4_shape_faults_has_each_one(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    code, out = _check(_site(fixtures, tmp_path, name="docs-shape-faults"), capsys)
    assert code == 1
    found = _shape(out)
    assert "SH-01 index.html:13 the Frame has no right column, and the page needs 2 side columns" in found
    wrong = "the page has the parts 1 #how-it-works, 2 #idea, 3 #architecture, 4 #docs, 5 #faq"
    assert (
        f"SH-02 index.html:57 {wrong}, and the spec has 1 #idea, 2 #how-it-works, 3 #architecture, 4 #docs, 5 #faq"
        in found
    )
    assert "SH-03 index.html:16 the page has no ProgressBar for the reading progress" in found
    assert sum("an h1 is outside the PageTitle" in line for line in found) == 5
    assert sorted({line.split(" ")[0] for line in found}) == ["SH-01", "SH-02", "SH-03", "SH-04", "SH-05", "SH-09"]


def test_a_foot_with_no_box_of_its_own_is_a_finding(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    edits = (('<div class="live-docs-foot">\n', ""), (END, END.replace("</div></div></aside>", "</div></aside>")))
    code, out = _check(_site(fixtures, tmp_path, *edits), capsys)
    text = "the progress, the links and the mode have no box of their own at the end of the left column"
    assert _shape(out) == [f"SH-09 index.html:28 {text}"]
    assert code == 1


def test_a_left_column_with_no_outside_link_is_a_finding(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    edits = ((f'href="{CODE}"', 'href="#docs"'), (f'href="{OWNER}"', 'href="#faq"'))
    code, out = _check(_site(fixtures, tmp_path, *edits), capsys)
    assert _shape(out) == [
        f"SH-09 index.html:16 the left column has no link to {OWNER} of the spec",
        f"SH-09 index.html:16 the left column has no link to {CODE} of the spec",
        "SH-09 index.html:16 the left column has no outside link",
    ]
    assert code == 1


def test_an_icon_button_for_the_mode_and_a_source_link_after_a_part_are_right(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    edits = ((MODE, ICON), ("</section>\n<section", PART_END.format("source") + "\n<section"))
    code, out = _check(_site(fixtures, tmp_path, *edits), capsys)
    assert _shape(out) == []
    assert code == 0


def test_a_part_on_a_page_of_its_own_is_a_finding(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    root = _site(fixtures, tmp_path)
    home = (root / HOME).read_text(encoding="utf-8")
    end = home.index('<section class="ui-part" id="how-it-works"')
    page = home[:end] + home[home.index('<footer class="ui-page-foot"') :]
    (root / "web/dist/idea").mkdir()
    (root / "web/dist/idea/index.html").write_text(page, encoding="utf-8")
    code, out = _check(root, capsys)
    assert "SH-06 idea/index.html:60 a part is on a page of its own, and all parts are on the home page" in out
    assert code == 1


def test_a_page_with_no_page_foot_is_a_finding(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    edit = ('<footer class="ui-page-foot" data-part="root">', "<footer>")
    code, out = _check(_site(fixtures, tmp_path, edit, page="web/dist/docs/returns/index.html"), capsys)
    assert _shape(out) == ["SH-08 docs/returns/index.html:1 the page has no PageFoot"]
    assert code == 1


@pytest.mark.parametrize(("text", "wanted"), STYLES)
def test_the_css_of_the_site_changes_no_part_of_the_kit(
    text: str, wanted: str, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    root = _site(fixtures, tmp_path)
    (root / "web/src/styles").mkdir(parents=True)
    (root / "web/src/styles/site.css").write_text(text, encoding="utf-8")
    code, out = _check(root, capsys)
    assert _shape(out) == [wanted]
    assert code == 1


def test_a_variable_of_the_kit_and_a_local_class_are_right_in_the_css(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    root = _site(fixtures, tmp_path)
    for name in ("web/src/styles/site.css", "web/node_modules/a/a.css", "web/build/b.css", "web/.astro/c.css"):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(RIGHT if "src" in name else ".ui-button { color: #333 }", encoding="utf-8")
    code, out = _check(root, capsys)
    assert _shape(out) == []
    assert code == 0


FOOT_CSS = """
.docs-frame {
  --ui-type-small-size: 14px;
}

.docs-frame > [data-part$='-toggle'] button[aria-expanded='true'] > svg {
  background: linear-gradient(currentcolor 0 0) 3px 4px / 3px 8px no-repeat;
}

.live-docs-mode button[aria-pressed='true'] > [data-icon='moon'] {
  display: none;
}

@container ui-frame (width >= 880px) {
  .docs-frame > [data-slot='left'] {
    grid-template-rows: auto auto 1fr auto;
    align-content: stretch;
  }

  .live-docs-foot {
    position: sticky;
    inset-block-end: 0;
    padding-block: var(--ui-space-4) var(--ui-space-6);
    background: var(--ui-color-side);
  }
}
"""


@pytest.mark.req("DK-05")
def test_the_local_css_for_the_foot_and_the_icons_is_right(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    root = _site(fixtures, tmp_path)
    (root / "web/src/styles").mkdir(parents=True)
    (root / "web/src/styles/site.css").write_text(FOOT_CSS, encoding="utf-8")
    code, out = _check(root, capsys)
    assert _shape(out) == []
    assert code == 0


@pytest.mark.parametrize("name", ["src/pages/index.astro", "src/routes/+page.svelte"])
def test_a_style_block_of_a_page_file_is_css_of_the_site(
    name: str, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    root = _site(fixtures, tmp_path)
    (root / "web" / name).parent.mkdir(parents=True, exist_ok=True)
    text = "<p>#333 is text</p>\n<style>\n  .ui-toc {\n    color: #abcdef;\n  }\n</style>\n"
    (root / "web" / name).write_text(text, encoding="utf-8")
    code, out = _check(root, capsys)
    assert _shape(out) == [
        f"SH-13 {name}:3 the selector .ui-toc changes a part of the kit",
        f"SH-13 {name}:4 the colour #abcdef is fixed: use a --ui- variable",
    ]
    assert code == 1


@pytest.mark.parametrize("library", ["astro", "svelte", "react"])
def test_the_example_of_the_kit_has_6_parts_and_part_ends_in_each_library(
    library: str, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    root = _site(fixtures, tmp_path)
    shutil.copyfile(fixtures / "kit-pages" / library / "index.html", root / HOME)
    code, out = _check(root, capsys)
    found = _shape(out)
    wrong = "the PartNav has 1 About the service, 2 Set up, 3 Architecture, 4 Reference, 5 Questions, 6 Results"
    assert sum(wrong in line for line in found) == 2
    assert sum(line.startswith("SH-07") for line in found) == 10
    assert code == 1


@pytest.mark.parametrize(
    ("framework", "wanted", "code"),
    [
        ("astro", "LD-34 index.html:1 the scripts of the page have 40.2 KB compressed, and the limit is 30 KB", 1),
        (
            "svelte",
            "note: index.html:1 the scripts of the page have 40.2 KB compressed. The limit of 30 KB is for Astro",
            0,
        ),
        (
            "react",
            "note: index.html:1 the scripts of the page have 40.2 KB compressed. The limit of 30 KB is for Astro",
            0,
        ),
    ],
)
def test_the_limit_of_the_scripts_is_for_a_site_in_astro(
    framework: str, wanted: str, code: int, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    root = _site(fixtures, tmp_path, ('framework = "astro"', f'framework = "{framework}"'), page=SPEC)
    (root / "web/dist/_astro/site.js").write_bytes(random.Random(7).randbytes(40_000))  # noqa: S311
    found, out = _check(root, capsys)
    assert wanted in out
    assert out[-1] == f"docs check: 3 pages, {code * 3} findings, 2 checks not run"
    assert found == code


@pytest.mark.req("DK-05")
@pytest.mark.parametrize(
    ("name", "codes"),
    [("docs-orders", []), ("docs-shape-faults", ["SH-01", "SH-02", "SH-03", "SH-04", "SH-05", "SH-09"])],
)
def test_the_shape_rules_give_the_codes_of_a_site(name: str, codes: list[str], fixtures: Path) -> None:
    web = fixtures / name / "web"
    found = shape_rules.check(site.load(web / "dist", ""), spec_file.load(web / "live-docs.toml"))
    assert sorted({finding.rule for finding in found}) == codes


@pytest.mark.req("DK-05")
def test_the_left_column_has_its_marks_in_the_order_of_the_page(fixtures: Path) -> None:
    web = fixtures / "docs-orders/web"
    shell = Shell(site.load(web / "dist", "").named["index.html"])
    assert shell.left is not None
    assert [kind for kind, _ in shape_foot.marks(shell.left)] == ["list", "progress", "link", "link", "mode"]
    assert list(shape_foot.left_foot(shell, spec_file.load(web / "live-docs.toml"))) == []


@pytest.mark.req("DK-05")
def test_the_css_check_reads_the_source_files_and_not_the_built_ones(tmp_path: Path) -> None:
    files = {"src/site.css": ".side { color: #333; }\n", "dist/site.css": ".ui-button { margin: 0; }\n"}
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    assert [path.name for path in shape_css.files(tmp_path)] == ["site.css"]
    assert [finding.text() for finding in shape_css.check(tmp_path)] == [
        "SH-13 src/site.css:1 the colour #333 is fixed: use a --ui- variable"
    ]
