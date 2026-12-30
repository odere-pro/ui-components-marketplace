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
        "readme: README.md, 7 lines",
        "tasks: Makefile, 6 targets",
        "tasks: web/package.json, 1 script",
        "command line: pyproject.toml, 1 command",
        "API schema: api/openapi.json, 5 paths with 6 operations",
        "MCP server: none found",
        "results: eval/results.json, 3 results",
        "results: web/src/data/results.json, 3 results",
        "test results: none found",
        "decisions: none found",
        "diagrams: none found",
        "documents: ., 1 file",
        "documents: docs, 2 files",
        "app: web/package.json, astro with @odere-pro/ui-components-kit-astro",
        "repository: none found",
        "docs sources: 10 sources, 5 kinds with none",
    ]


def test_a_project_with_no_api_says_so(bare: Write, capsys: Capture) -> None:
    code, out = _sources(bare({"README.md": "# A"}), capsys)
    assert code == 0
    assert "API schema: none found" in out
    assert out[-1] == "docs sources: 2 sources, 10 kinds with none"


def test_an_empty_project_is_not_a_pass(bare: Write, capsys: Capture) -> None:
    code, out = _sources(bare({"a.txt": "a"}), capsys)
    assert code == 1
    assert out[-1] == "docs sources: 0 sources, 12 kinds with none"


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
    assert f"tasks: Makefile, {count}" in out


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
    assert out[-1] == "docs sources: 2 sources, 10 kinds with none"


def test_a_lost_project_is_bad_input(tmp_path: Path, capsys: Capture) -> None:
    assert docs.main(["sources", "--root", str(tmp_path / "lost")]) == 2
    assert "is not a folder" in capsys.readouterr().err


def test_the_decisions_and_the_diagrams_have_their_folder_and_their_count(bare: Write, capsys: Capture) -> None:
    files = {
        "docs/adr/0001-a.md": "# A",
        "docs/adr/0002-b.md": "# B",
        "docs/decisions/c.md": "# C",
        "docs/diagrams/flow.svg": "<svg/>",
        "docs/diagrams/parts.mmd": "graph TD",
        "docs/logo.svg": "<svg/>",
        "design/screen.drawio": "<mxfile/>",
    }
    _, out = _sources(bare(files), capsys)
    assert [line for line in out if line.startswith(("decisions", "diagrams"))] == [
        "decisions: docs/adr, 2 files",
        "decisions: docs/decisions, 1 file",
        "diagrams: design, 1 file",
        "diagrams: docs/diagrams, 2 files",
    ]


@pytest.mark.parametrize(
    ("needs", "wanted"),
    [
        ({"astro": "^7.0.0"}, "astro with no @odere-pro library"),
        ({"@sveltejs/kit": "^3.0.0", "svelte": "^5.0.0"}, "svelte with no @odere-pro library"),
        (
            {"svelte": "^5.0.0", "@odere-pro/ui-components-kit-svelte": "^1.0.0"},
            "svelte with @odere-pro/ui-components-kit-svelte",
        ),
        (
            {"react": "^19.0.0", "@odere-pro/ui-components-kit-react": "^1.0.0"},
            "react with @odere-pro/ui-components-kit-react",
        ),
    ],
)
def test_an_app_has_its_framework_and_its_library(
    needs: dict[str, str], wanted: str, bare: Write, capsys: Capture
) -> None:
    files = {
        "site/package.json": json.dumps({"devDependencies": needs}),
        "tool/package.json": json.dumps({"name": "a"}),
    }
    _, out = _sources(bare(files), capsys)
    assert [line for line in out if line.startswith("app")] == [f"app: site/package.json, {wanted}"]


def test_an_mcp_server_is_found_in_the_settings_and_in_the_needs_of_a_package(bare: Write, capsys: Capture) -> None:
    files = {
        ".mcp.json": json.dumps({"mcpServers": {"a": {}, "b": {}}}),
        "pyproject.toml": '[project]\nname = "a"\ndependencies = ["mcp>=1.2", "httpx"]\n',
        "js/package.json": json.dumps({"dependencies": {"@modelcontextprotocol/sdk": "^1.0.0"}}),
    }
    _, out = _sources(bare(files), capsys)
    assert [line for line in out if line.startswith("MCP server")] == [
        "MCP server: .mcp.json, 2 servers",
        "MCP server: js/package.json, needs @modelcontextprotocol/sdk",
        "MCP server: pyproject.toml, needs mcp",
    ]


def test_the_repository_name_gives_the_sub_folder(bare: Write, fixtures: Path, capsys: Capture) -> None:
    url = (fixtures / "git-remotes.txt").read_text(encoding="utf-8").split()[2]
    root = bare({".git/config": f'[remote "origin"]\n\turl = {url}\n', "README.md": "# A\nB\n"})
    _, out = _sources(root, capsys)
    assert "repository: store-orders, sub-folder /store-orders" in out
    assert "readme: README.md, 2 lines" in out
