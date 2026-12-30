from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from site_facts import main

pytestmark = pytest.mark.req("MP-03")

ROOT = Path(__file__).resolve().parents[1]


def _copy(folder: Path) -> Path:
    copy = folder / "repo"
    for name in (".claude-plugin", "docs"):
        shutil.copytree(ROOT / name, copy / name)
    for name in ("Makefile", "README.md"):
        shutil.copy(ROOT / name, copy / name)
    for plugin in ("docs-kit", "design-principles"):
        source = ROOT / "plugins" / plugin
        shutil.copytree(source / ".claude-plugin", copy / "plugins" / plugin / ".claude-plugin")
        shutil.copytree(source / "skills", copy / "plugins" / plugin / "skills")
        shutil.copytree(source / "src", copy / "plugins" / plugin / "src", ignore=shutil.ignore_patterns("test_*"))
    listed = json.loads((copy / ".claude-plugin/marketplace.json").read_text("utf-8"))
    listed["plugins"] = [one for one in listed["plugins"] if one["name"] in {"docs-kit", "design-principles"}]
    (copy / ".claude-plugin/marketplace.json").write_text(json.dumps(listed), "utf-8")
    return copy


def _read(copy: Path, name: str) -> object:
    return json.loads((copy / "site/src/data" / name).read_text("utf-8"))


def test_export_writes_counts_commands_and_documents(tmp_path: Path) -> None:
    copy = _copy(tmp_path)
    assert main(["--root", str(copy)]) == 0
    results = {row["name"]: row["value"] for row in _read(copy, "results.json")["results"]}  # type: ignore[index]
    assert results["Plugins"] == 2
    assert results["Skills"] == len(list(copy.glob("plugins/*/skills/*/SKILL.md")))
    assert results["Decisions"] == len(list((copy / "docs/adr").glob("*.md")))
    commands = _read(copy, "commands.json")
    plugin = {row["command"] for row in commands["plugin"]}  # type: ignore[index]
    assert "PYTHONPATH=plugins/docs-kit/src python3 -m ui_docs sources" in plugin
    assert "PYTHONPATH=plugins/docs-kit/src python3 -m ui_docs check --help" in plugin
    assert "PYTHONPATH=plugins/design-principles/src python3 -m ui_principles.contrast --help" in plugin
    make = {row["name"]: row["group"] for row in commands["make"]}  # type: ignore[index]
    assert make["check"] == "Gate"
    assert make["evals"] == "Model runs"
    assert commands["install"][0]["code"].startswith("claude plugin marketplace add")  # type: ignore[index]
    documents = _read(copy, "documents.json")
    assert not documents[0]["text"].startswith("---")  # type: ignore[index]


def test_two_runs_give_equal_files(tmp_path: Path) -> None:
    copy = _copy(tmp_path)
    assert main(["--root", str(copy)]) == 0
    first = {path.name: path.read_bytes() for path in (copy / "site/src/data").iterdir()}
    assert main(["--root", str(copy)]) == 0
    assert first == {path.name: path.read_bytes() for path in (copy / "site/src/data").iterdir()}


def test_a_version_drift_stops_the_export(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    copy = _copy(tmp_path)
    manifest = copy / "plugins/docs-kit/.claude-plugin/plugin.json"
    data = json.loads(manifest.read_text("utf-8"))
    data["version"] = "9.9.9"
    manifest.write_text(json.dumps(data), "utf-8")
    assert main(["--root", str(copy)]) == 2
    assert "other versions" in capsys.readouterr().err
    assert not (copy / "site/src/data/results.json").exists()


def test_a_missing_marketplace_stops_the_export(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    copy = _copy(tmp_path)
    (copy / ".claude-plugin/marketplace.json").unlink()
    assert main(["--root", str(copy)]) == 2
    assert "is missing" in capsys.readouterr().err
