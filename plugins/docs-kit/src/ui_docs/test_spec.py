from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from ui_docs import cli as docs
from ui_docs import spec_file

pytestmark = pytest.mark.req("DK-03")

Capture = pytest.CaptureFixture[str]
SPEC = "web/live-docs.toml"
CARD = '[[part.card]]\ntitle = "I want the numbers"\ntext = "See each result of the last run."\ntarget = "results"\n'


def _project(fixtures: Path, to: Path, *edits: tuple[str, str]) -> Path:
    root = to / "docs-orders"
    shutil.copytree(fixtures / "docs-orders", root)
    text = (root / SPEC).read_text(encoding="utf-8")
    for old, new in edits:
        assert old in text
        text = text.replace(old, new, 1)
    (root / SPEC).write_text(text, encoding="utf-8")
    return root


def _spec(root: Path, capsys: Capture) -> tuple[int, list[str]]:
    code = docs.main(["spec", "--file", str(root / SPEC), "--root", str(root)])
    return code, capsys.readouterr().out.splitlines()


def test_a_right_spec_passes(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    code, out = _spec(_project(fixtures, tmp_path), capsys)
    assert out == ["spec: 5 numbered parts, 8 sections, 0 findings, 0 notes"]
    assert code == 0


def test_a_spec_with_no_faq_passes(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    text = (fixtures / "docs-orders" / SPEC).read_text(encoding="utf-8")
    faq = text[text.index('[[part]]\nkind = "faq"') :]
    code, out = _spec(_project(fixtures, tmp_path, (faq, "")), capsys)
    assert out == ["spec: 4 numbered parts, 7 sections, 0 findings, 0 notes"]
    assert code == 0


@pytest.mark.parametrize(
    ("old", "new", "wanted"),
    [
        (
            'framework = "astro"',
            'framework = "astro"\ncolour = "red"',
            'SP-01 web/live-docs.toml:1 the spec has the key "colour"',
        ),
        (
            'lead = "Store orders adds up each open order of a store."\n',
            "",
            'SP-01 web/live-docs.toml:1 the spec has no "lead"',
        ),
        (
            'block = "text"\nsource = "README.md"',
            'block = "text"\nsource = 4',
            'SP-01 web/live-docs.toml:36 the key "source" of a section is not a str',
        ),
        ('framework = "astro"', 'framework = "vue"', 'SP-02 web/live-docs.toml:1 the framework is "vue"'),
        ('kind = "idea"', 'kind = "results"', 'SP-03 web/live-docs.toml:32 the kind "results" is not in the thread'),
        ('kind = "idea"', 'kind = "docs"', 'SP-03 web/live-docs.toml:69 the kind "docs" is in the spec 2 times'),
        (
            'kind = "architecture"',
            'kind = "docs"',
            'SP-03 web/live-docs.toml:1 the spec has no part of the kind "architecture"',
        ),
        ('kind = "landing"', 'kind = "faq"', "SP-03 web/live-docs.toml:1 the parts are not in the order of the thread"),
        (
            'title = "Documentation"',
            'title = "Reference"',
            'SP-04 web/live-docs.toml:69 the part "docs" has the title "Reference", and its title is "Documentation"',
        ),
        (
            'title = "FAQ"',
            'title = "Questions"',
            'SP-04 web/live-docs.toml:89 the part "faq" has the title "Questions", and its title is "FAQ"',
        ),
        ('title = "Idea and results"', 'title = ""', 'SP-04 web/live-docs.toml:32 the part "idea" has no title'),
        (
            'block = "result-tiles"',
            'block = "tabs"',
            'SP-05 web/live-docs.toml:42 the block "tabs" is not a block of a section',
        ),
        (
            'block = "result-tiles"',
            'block = "shell"',
            'SP-05 web/live-docs.toml:42 the block "shell" is not a block of a section',
        ),
        (
            'source = "eval/results.json"',
            'source = "eval/numbers.json"',
            "SP-06 web/live-docs.toml:42 the source eval/numbers.json is not in the project",
        ),
        (
            'source = "eval/results.json"\n',
            "",
            'SP-06 web/live-docs.toml:42 the section "The results of the last run" has no source',
        ),
        (
            'block = "command-reference"',
            'block = "steps-with-commands"',
            "SP-07 web/live-docs.toml:73 the block steps-with-commands with the source Makefile is also at line 53",
        ),
        (CARD, "", "SP-08 web/live-docs.toml:18 the landing has 1 card, and it needs 2 to 4"),
        (
            'target = "results"',
            'target = "numbers"',
            'SP-08 web/live-docs.toml:27 the card "I want the numbers" goes to "numbers"',
        ),
        (
            'source = "docs/questions.json"',
            'source = "eval/results.json"',
            "SP-09 web/live-docs.toml:93 eval/results.json is not a JSON list of questions",
        ),
        ('mcp = "none"\n', "", 'SP-10 web/live-docs.toml:1 the table "covers" has no "mcp"'),
        (
            'api = "endpoints"',
            'api = "api"',
            'SP-10 web/live-docs.toml:1 "api" of the table "covers" names "api", which is no section',
        ),
        (
            'mcp = "none"',
            'mcp = "none"\nsdk = "none"',
            'SP-10 web/live-docs.toml:1 the table "covers" has the key "sdk"',
        ),
        ('id = "results"', 'id = "jobs"', 'SP-11 web/live-docs.toml:42 the id "jobs" is also the id of line 36'),
        ('id = "results"', 'id = "docs"', 'SP-11 web/live-docs.toml:42 the id "docs" is also the id of a part'),
    ],
)
def test_each_fault_of_a_spec_has_a_finding_with_its_line(
    old: str, new: str, wanted: str, fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    code, out = _spec(_project(fixtures, tmp_path, (old, new)), capsys)
    assert code == 1
    assert [line for line in out if line.startswith(wanted)], out


def test_a_sixth_numbered_part_becomes_a_section_or_a_document_page(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    more = (
        '\n[[part]]\nkind = "results"\ntitle = "Results"\n\n'
        '[[part.section]]\ntitle = "More"\nblock = "text"\nsource = "README.md"\n'
    )
    root = _project(fixtures, tmp_path, ('source = "docs/questions.json"\n', f'source = "docs/questions.json"\n{more}'))
    code, out = _spec(root, capsys)
    assert code == 1
    text = "the spec has 6 numbered parts, and the thread has 5 or less: make the content a section or a document page"
    assert f"SP-03 web/live-docs.toml:98 {text}" in out


def test_a_landing_holds_no_section_and_a_numbered_part_holds_1(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    section = '[[part.section]]\ntitle = "Run it"\nid = "run"\nblock = "steps-with-commands"\nsource = "Makefile"\n'
    root = _project(
        fixtures,
        tmp_path,
        (section, ""),
        (CARD, f'{CARD}\n[[part.section]]\ntitle = "Run it"\nid = "run"\nblock = "text"\nsource = "Makefile"\n'),
    )
    code, out = _spec(root, capsys)
    assert code == 1
    assert "SP-05 web/live-docs.toml:32 the landing has a section, and it holds only the title and the cards" in out
    assert 'SP-05 web/live-docs.toml:55 the part "how-it-works" has no section' in out


def test_a_question_with_no_source_is_named(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    root = _project(fixtures, tmp_path)
    path = root / "docs/questions.json"
    path.write_text(path.read_text(encoding="utf-8").replace('"source": "README.md"', '"source": ""'), encoding="utf-8")
    code, out = _spec(root, capsys)
    assert out[0] == "SP-09 web/live-docs.toml:93 1 question of docs/questions.json with no source: test-data"
    assert code == 1


def test_the_spec_asks_for_the_links_of_the_owner_when_it_has_only_the_repository(
    fixtures: Path, tmp_path: Path, capsys: Capture
) -> None:
    owner = '[[link]]\nlabel = "Owner"\nhref = "https://example.com/owner"\n'
    code, out = _spec(_project(fixtures, tmp_path, (owner, "")), capsys)
    assert out == [
        "note: the only outside link is the repository. Ask the owner for the other links of the left column",
        "spec: 5 numbered parts, 8 sections, 0 findings, 1 note",
    ]
    assert code == 0


def test_a_vague_acceptance_line_gets_a_note(fixtures: Path, tmp_path: Path, capsys: Capture) -> None:
    old = "Each target has 1 row, and a press on its command copies it"
    code, out = _spec(_project(fixtures, tmp_path, (old, "The table should look better")), capsys)
    assert (
        out[0] == 'note: web/live-docs.toml:73 the acceptance line has the word "should". Give the case and its value'
    )
    assert code == 0


@pytest.mark.parametrize(("text", "wanted"), [(None, "is not a file"), ("framework = [", "is not TOML")])
def test_a_spec_that_code_cannot_read_is_bad_input(
    text: str | None, wanted: str, tmp_path: Path, capsys: Capture
) -> None:
    path = tmp_path / "live-docs.toml"
    if text is not None:
        path.write_text(text, encoding="utf-8")
    assert docs.main(["spec", "--file", str(path), "--root", str(tmp_path)]) == 2
    assert wanted in capsys.readouterr().err


@pytest.mark.req("DK-03")
def test_the_spec_file_gives_each_part_with_its_line(fixtures: Path) -> None:
    plan = spec_file.load(fixtures / "docs-orders/web/live-docs.toml")
    assert not plan.faults
    assert [(part.kind, part.line) for part in plan.parts] == [
        ("landing", 18),
        ("idea", 32),
        ("how-it-works", 49),
        ("architecture", 59),
        ("docs", 69),
        ("faq", 89),
    ]
    assert (len(plan.numbered), len(plan.sections), len(plan.links)) == (5, 8, 2)
    assert spec_file.slug("How it works: 2 steps") == "how-it-works-2-steps"
