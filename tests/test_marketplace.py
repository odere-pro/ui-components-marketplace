from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.req("MP-01")

ROOT = Path(__file__).resolve().parents[1]


def _json(path: Path) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return loaded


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


def test_only_the_astro_plugin_needs_the_other_plugins() -> None:
    needs = {
        path.name: _json(path / ".claude-plugin" / "plugin.json").get("dependencies", [])
        for path in (ROOT / "plugins").iterdir()
        if path.is_dir()
    }
    assert needs == {"astro-kit": ["design-principles", "storybook-kit"], "design-principles": [], "storybook-kit": []}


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
def test_a_joined_case_loads_the_astro_plugin_and_one_that_it_needs(case: Path) -> None:
    text = (case / "case.yaml").read_text(encoding="utf-8")
    assert "\ntags: [joined]\n" in text
    listed = re.search(r"^plugins: \[(.+)\]$", text, re.MULTILINE)
    assert listed is not None
    launcher = "''''exec python3 -I \"$0\" \"$@\" # '''"
    assert (case / "scaffold.py").read_text(encoding="utf-8").splitlines()[0] == launcher
    names = [entry.strip().removeprefix("../../") for entry in listed.group(1).split(",")]
    assert names[0] == "astro-kit"
    assert set(names[1:]) < {"design-principles", "storybook-kit"}
    for name in names:
        started = name.replace("-", r"\-")
        assert f"(?:{started}:)?" in text
