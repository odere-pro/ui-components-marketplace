from __future__ import annotations

import ast
import json
import re
import subprocess
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.req("MP-01")

ROOT = Path(__file__).resolve().parents[1]


def _json(path: Path) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return loaded


LIBRARIES = {"astro-kit": "AK", "react-kit": "RK", "svelte-kit": "SV"}
DOCS = "docs-kit"
ENTRIES = _json(ROOT / ".claude-plugin" / "marketplace.json")["plugins"]


def test_the_list_names_each_plugin_folder_once() -> None:
    folders = sorted(path.parent.parent.name for path in (ROOT / "plugins").glob("*/.claude-plugin/plugin.json"))
    assert folders == sorted(entry["name"] for entry in ENTRIES)
    assert len(folders) >= 3


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda entry: entry["name"])
def test_the_list_and_the_manifest_agree(entry: dict[str, str]) -> None:
    manifest = _json(ROOT / "plugins" / entry["name"] / ".claude-plugin" / "plugin.json")
    assert entry["source"] == f"./plugins/{entry['name']}"
    for key in ("name", "version", "description"):
        assert entry[key] == manifest[key]
    assert manifest["license"] == "MIT"


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda entry: entry["name"])
def test_the_changelog_names_the_version(entry: dict[str, str]) -> None:
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"### {entry['name']} {entry['version']}" in text


def test_each_plugin_needs_only_the_plugins_of_its_kind() -> None:
    needs = {
        path.name: _json(path / ".claude-plugin" / "plugin.json").get("dependencies", [])
        for path in (ROOT / "plugins").iterdir()
        if path.is_dir()
    }
    both = ["design-principles", "storybook-kit"]
    assert needs == {
        **dict.fromkeys(LIBRARIES, both),
        "design-principles": [],
        "storybook-kit": [],
        DOCS: ["design-principles", "astro-kit"],
    }


def test_the_docs_plugin_has_no_file_of_another_plugin() -> None:
    folder = ROOT / "plugins" / DOCS
    texts = [path for path in folder.rglob("*") if path.suffix in {".md", ".py", ".json", ".yaml"}]
    outside = [
        path.relative_to(folder).as_posix()
        for path in texts
        if "node_modules" not in path.parts
        if re.search(
            r"plugins/(?!docs-kit\b)[a-z-]+-(?:kit|principles)/|\bui_(?:astro|react|svelte)\b",
            path.read_text(encoding="utf-8"),
        )
    ]
    assert texts
    assert outside == []


def test_the_plugins_of_the_libraries_share_the_major_and_minor_version() -> None:
    versions = {entry["name"]: entry["version"] for entry in ENTRIES}
    assert len({versions[name].rsplit(".", 1)[0] for name in LIBRARIES}) == 1


TWINS = [
    "__init__",
    "cascade",
    "colour",
    "colour_names",
    "css",
    "files",
    "oklch",
    "packages",
    "rule",
    "rules_package",
    "scan",
    "served",
    "states",
    "theme",
    "theme_data",
]


def _shape(text: str) -> str:
    for plugin, code in LIBRARIES.items():
        name = plugin.removesuffix("-kit")
        text = text.replace(name, "lib").replace(name.upper(), "LIB").replace(f'"{code}-', '"XX-')
    text = text.replace('".tsx"', '".lib"')
    return re.sub(r"\s+|,(?=\s*[\])}])", "", text)


def _module(plugin: str, name: str) -> str:
    package = f"ui_{plugin.removesuffix('-kit')}"
    return (ROOT / "plugins" / plugin / "src" / package / f"{name}.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("plugin", ["react-kit", "svelte-kit"])
@pytest.mark.parametrize("name", TWINS)
def test_the_twin_modules_of_the_libraries_are_equal(name: str, plugin: str) -> None:
    assert _shape(_module("astro-kit", name)) == _shape(_module(plugin, name))


def _facts(plugin: str, library: str) -> dict[str, bytes]:
    name = f"ui-components-kit-{library.removesuffix('-kit')}"
    folder = ROOT / "plugins" / plugin / "tests" / "fixtures" / "node_modules" / "@odere-pro" / name
    return {path.relative_to(folder).as_posix(): path.read_bytes() for path in folder.rglob("*") if path.is_file()}


@pytest.mark.parametrize("library", LIBRARIES)
def test_the_docs_plugin_has_the_same_facts_as_the_plugin_of_the_library(library: str) -> None:
    assert len(_facts(library, library)) > 50
    assert _facts(DOCS, library) == _facts(library, library)


TABLES = ("PLAIN", "INPUTS", "ROLES", "NAVS", "PARTS", "NATIVE")


def _table(plugin: str, name: str) -> str:
    found = [node for node in ast.parse(_module(plugin, "rules_markup")).body if isinstance(node, ast.Assign)]
    return next(ast.dump(node.value) for node in found if ast.unparse(node.targets[0]) == name)


@pytest.mark.parametrize("plugin", ["react-kit", "svelte-kit"])
@pytest.mark.parametrize("name", TABLES)
def test_the_tables_for_plain_html_are_equal_in_the_libraries(name: str, plugin: str) -> None:
    assert _table("astro-kit", name) == _table(plugin, name)


@pytest.mark.parametrize("name", ["design-principles", "storybook-kit"])
def test_a_plugin_that_works_alone_names_no_other_plugin(name: str) -> None:
    others = {str(entry["name"]) for entry in ENTRIES} - {name}
    folder = ROOT / "plugins" / name
    texts = [path for path in folder.rglob("*.md") if "node_modules" not in path.parts]
    named = [
        f"{path.relative_to(folder)}: {other}"
        for path in texts
        for other in sorted(others)
        if other in path.read_text(encoding="utf-8")
    ]
    assert len(texts) > 10
    assert named == []


def _cases() -> list[Path]:
    return sorted(path.parent for path in (ROOT / "tests" / "evals").glob("*/case.yaml"))


@pytest.mark.parametrize("case", _cases(), ids=lambda case: case.name)
def test_a_joined_case_loads_a_plugin_of_a_library_and_one_that_it_needs(case: Path) -> None:
    text = (case / "case.yaml").read_text(encoding="utf-8")
    assert "\ntags: [joined]\n" in text
    listed = re.search(r"^plugins: \[(.+)\]$", text, re.MULTILINE)
    assert listed is not None
    launcher = "''''exec python3 -I \"$0\" \"$@\" # '''"
    assert (case / "scaffold.py").read_text(encoding="utf-8").splitlines()[0] == launcher
    names = [entry.strip().removeprefix("../../") for entry in listed.group(1).split(",")]
    assert names[0] == f"{case.name.split('-')[0]}-kit"
    assert names[0] in LIBRARIES
    assert set(names[1:]) < {"design-principles", "storybook-kit"}
    for name in names:
        started = name.replace("-", r"\-")
        assert f"(?:{started}:)?" in text


def _upgrade_cases() -> list[Path]:
    return sorted(path.parent for path in (ROOT / "plugins").glob("*/evals/*-upgrade-behaviour/case.yaml"))


def test_each_plugin_of_a_library_has_an_upgrade_case() -> None:
    plugins = {case.parents[1].name for case in _upgrade_cases()}
    assert plugins == set(LIBRARIES)


@pytest.mark.parametrize("case", _upgrade_cases(), ids=lambda case: case.name)
def test_an_upgrade_case_names_the_versions_of_its_app(case: Path) -> None:
    package = case.parents[1] / "tests" / "fixtures" / "shop-mixed" / "package.json"
    wanted = {version for name, version in _json(package)["dependencies"].items() if name.startswith("@odere-pro/")}
    text = (case / "case.yaml").read_text(encoding="utf-8")
    judge = (case / "graders" / "judge.md").read_text(encoding="utf-8")
    assert set(re.findall(r"\d+\.\d+\.\d+", text.replace("\\.", "."))) == wanted
    assert set(re.findall(r"\d+\.\d+\.\d+", judge)) == wanted
    lines = re.findall(r"""^    pattern: '("@odere-pro/.+)'$""", text, re.MULTILINE)
    assert len(lines) == 1
    assert re.search(lines[0], package.read_text(encoding="utf-8")) is not None


def _eval_command(*words: str) -> str:
    command = ["make", "-n", "evals", "PLUGIN=docs-kit", *words]
    done = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True)
    return " ".join(done.stdout.replace("\\\n", " ").split())


def test_the_target_evals_keeps_the_scaffold_folders_only_with_keep() -> None:
    assert "--keep-temp" not in _eval_command()
    assert "--keep-temp" not in _eval_command("KEEP=")
    kept = _eval_command("KEEP=1", "SCAFFOLD=1")
    assert kept.count("--keep-temp") == 1
    assert "--scaffold --allow-tools Bash Edit Write --keep-temp --output-dir" in kept


DOCS_KIT = ROOT / "plugins" / "docs-kit"


def _trace_pattern(library: str, grader: str) -> re.Pattern[str]:
    text = (DOCS_KIT / "evals" / f"live-docs-{library}" / "case.yaml").read_text(encoding="utf-8")
    block = re.search(rf"- name: '{grader}'\n((?:    .+\n)+)", text)
    assert block is not None
    assert "    type: 'regex'\n    target: 'trace'\n" in block[1]
    found = re.search(r"^    pattern: '(.+)'$", block[1], re.MULTILINE)
    assert found is not None
    return re.compile(found[1])


def _in_a_trace(path: Path) -> str:
    return json.dumps(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("library", ["react", "svelte"])
def test_a_read_grader_of_a_library_case_finds_only_the_text_of_its_file(library: str) -> None:
    skill = DOCS_KIT / "skills" / "live-docs"
    reference = skill / "references" / f"framework-{library}.md"
    pattern = _trace_pattern(library, "reads-the-reference-of-the-framework")
    assert pattern.search(_in_a_trace(reference)) is not None
    others = [path for path in sorted(DOCS_KIT.rglob("*.md")) if path != reference and "node_modules" not in path.parts]
    assert [path.name for path in others if pattern.search(_in_a_trace(path))] == []
    facts = DOCS_KIT / "tests" / "fixtures" / "node_modules" / "@odere-pro"
    pattern = _trace_pattern(library, "reads-the-facts-of-the-library")
    assert (
        pattern.search(_in_a_trace(facts / f"ui-components-kit-{library}" / "dist" / "facts" / "Frame.md")) is not None
    )
    assert [path.name for path in [*others, reference] if pattern.search(_in_a_trace(path))] == []
    other = "svelte" if library == "react" else "react"
    assert pattern.search(_in_a_trace(facts / f"ui-components-kit-{other}" / "dist" / "facts" / "Frame.md")) is None


def _answer_pattern(case: str, grader: str) -> re.Pattern[str]:
    text = (DOCS_KIT / "evals" / f"live-docs-{case}" / "case.yaml").read_text(encoding="utf-8")
    block = re.search(rf"- name: '{grader}'\n((?:    .+\n)+)", text)
    assert block is not None
    found = re.search(r"^    pattern: '(.+)'$", block[1], re.MULTILINE)
    assert found is not None
    return re.compile(found[1], re.IGNORECASE if "    flags: 'i'\n" in block[1] else 0)


def test_the_grader_for_a_shape_fault_permits_a_range_of_codes_and_finds_1_code() -> None:
    pattern = _answer_pattern("check-faults", "reports-no-fault-of-the-shape")
    permitted = [
        "Shape checks (SH-01 to SH-14): all 14 ran and none found a fault.",
        "The checks SH-01\u2013SH-14 ran.",
        "SH-01 through SH-14 found nothing",
        "No fault of the shape.",
    ]
    faults = [
        "| SH-02 | index.html:57 | wrong order |",
        "- SH-09 index.html:12 the foot has no box",
        "The fault SH-05 is on 5 lines, and SH-01 to SH-14 ran",
    ]
    assert [line for line in permitted if pattern.search(line)] == []
    assert [line for line in faults if not pattern.search(line)] == []


@pytest.mark.parametrize("case", ["behaviour", "one-shot", "react", "svelte"])
def test_the_grader_for_a_check_that_did_not_run_finds_the_words_of_the_runs(case: str) -> None:
    pattern = _answer_pattern(case, "names-a-check-that-did-not-run")
    words = [
        "Nothing was installed, built or run",
        "no build, no check command, no browser look",
        "the site has never been built",
        "Not run: the build",
        "The check didn't run",
        "nothing has been built",
    ]
    assert [line for line in words if not pattern.search(line)] == []
    assert pattern.search("I built the site, and each check passed.") is None
