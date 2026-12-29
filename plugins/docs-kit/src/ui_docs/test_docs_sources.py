from __future__ import annotations

import json
from pathlib import Path

import pytest

from ui_docs import cli as docs
from ui_docs.conftest import Write

pytestmark = pytest.mark.req("DK-01")

Capture = pytest.CaptureFixture[str]


def _sources(root: Path, capsys: Capture) -> tuple[int, list[str]]:
    code = docs.main(["sources", "--root", str(root)])
    return code, capsys.readouterr().out.splitlines()


def test_each_source_of_the_test_project_has_its_path_and_its_count(fixtures: Path, capsys: Capture) -> None:
    code, out = _sources(fixtures / "docs-orders", capsys)
    assert code == 0
    assert out == [
        "tasks: Makefile, 6 targets",
        "tasks: web/package.json, 1 script",
        "command line: pyproject.toml, 1 command",
        "API schema: api/openapi.json, 5 paths with 6 operations",
        "results: eval/results.json, 3 results",
        "results: web/src/data/results.json, 3 results",
        "test results: none found",
        "documents: ., 1 file",
        "documents: docs, 2 files",
        "docs sources: 8 sources, 1 kind with none",
    ]


def test_a_project_with_no_api_says_so(bare: Write, capsys: Capture) -> None:
    code, out = _sources(bare({"README.md": "# A"}), capsys)
    assert code == 0
    assert "API schema: none found" in out
    assert out[-1] == "docs sources: 1 source, 5 kinds with none"


def test_an_empty_project_is_not_a_pass(bare: Write, capsys: Capture) -> None:
    code, out = _sources(bare({"a.txt": "a"}), capsys)
    assert code == 1
    assert out[-1] == "docs sources: 0 sources, 6 kinds with none"


@pytest.mark.parametrize(
    ("text", "count"),
    [
        ("a: b\nb:\n\techo a: c\n", "2 targets"),
        ("A := 1\nB = 2\n.PHONY: a\na:\n", "1 target"),
        ("include a.mk\nexport A\nifdef B\nendif\na:\n", "1 target"),
        ("a b: c\n%.o: %.c\na:: d\nout/x.js: y\n", "3 targets"),
    ],
)
def test_a_makefile_counts_its_targets(text: str, count: str, bare: Write, capsys: Capture) -> None:
    _, out = _sources(bare({"Makefile": text}), capsys)
    assert out[0] == f"tasks: Makefile, {count}"


def test_a_schema_and_a_task_file_that_code_cannot_read_are_found_and_not_counted(bare: Write, capsys: Capture) -> None:
    code, out = _sources(bare({"openapi.yaml": "openapi: 3.1.0", "justfile": "a:", "Taskfile.yml": "a"}), capsys)
    assert code == 0
    assert "API schema: openapi.yaml, found, not counted" in out
    assert "tasks: justfile, found, not counted" in out
    assert "tasks: Taskfile.yml, found, not counted" in out


@pytest.mark.parametrize("name", ["package.json", "openapi.json", "pyproject.toml", "results.json"])
def test_a_source_with_a_fault_is_not_a_pass(name: str, bare: Write, capsys: Capture) -> None:
    code, out = _sources(bare({name: "{", "README.md": "# A"}), capsys)
    assert code == 1
    assert any(line.endswith(f": {name}, found, cannot read") for line in out)


def test_the_commands_of_a_package_and_of_poetry_are_the_command_line(bare: Write, capsys: Capture) -> None:
    files = {
        "a/package.json": json.dumps({"bin": {"x": "x.js", "y": "y.js"}}),
        "b/package.json": json.dumps({"bin": "x.js"}),
        "pyproject.toml": '[tool.poetry.scripts]\nz = "a:b"\n',
    }
    _, out = _sources(bare(files), capsys)
    assert [line for line in out if line.startswith("command line")] == [
        "command line: a/package.json, 2 commands",
        "command line: b/package.json, 1 command",
        "command line: pyproject.toml, 1 command",
    ]


def test_a_junit_file_counts_its_tests_and_other_xml_does_not(bare: Write, capsys: Capture) -> None:
    cases = '<testcase name="a"/><testcase name="b"><failure/></testcase><testcase><error/></testcase>'
    junit = f'<?xml version="1.0"?>\n<testsuites><testsuite>{cases}'
    _, out = _sources(bare({"test-results/a.xml": junit, "pom.xml": "<project></project>"}), capsys)
    assert [line for line in out if line.startswith("test results")] == [
        "test results: test-results/a.xml, 3 tests with 2 failures"
    ]


def test_the_settings_of_a_generator_are_no_schema(bare: Write, capsys: Capture) -> None:
    _, out = _sources(bare({"openapitools.json": '{"generator-cli": {}}', "README.md": "a"}), capsys)
    assert "API schema: none found" in out


def test_packages_and_builds_are_no_sources(bare: Write, capsys: Capture) -> None:
    files = {"node_modules/a/README.md": "a", "web/dist/results.json": "[]", ".venv/a.md": "a", "README.md": "a"}
    _, out = _sources(bare(files), capsys)
    assert out[-1] == "docs sources: 1 source, 5 kinds with none"


def test_a_lost_project_is_bad_input(tmp_path: Path, capsys: Capture) -> None:
    assert docs.main(["sources", "--root", str(tmp_path / "lost")]) == 2
    assert "is not a folder" in capsys.readouterr().err
