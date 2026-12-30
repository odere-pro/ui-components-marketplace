from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from ui_docs import shape_css
from ui_docs.conftest import project

pytestmark = pytest.mark.req("DK-10")

PLUGIN = Path(__file__).resolve().parents[2]
ORDERS = "tests/fixtures/docs-orders"
FAULTS = "tests/fixtures/docs-faults/web"
SHAPE = "tests/fixtures/docs-shape-faults/web"
RUNS = [
    ("skills/live-docs/examples/sources.md", ("sources", "--root", ORDERS)),
    ("skills/live-docs/examples/blocks-run.md", ("blocks", "--root", "tests/fixtures")),
    ("skills/live-docs/examples/spec-good.md", ("spec", "--file", f"{ORDERS}/web/live-docs.toml", "--root", ORDERS)),
    (
        "skills/live-docs/examples/spec-bad.md",
        ("spec", "--file", "tests/fixtures/spec-faults/live-docs.toml", "--root", ORDERS),
    ),
    (
        "skills/live-docs-check/examples/check.md",
        (
            "check",
            "--site",
            f"{FAULTS}/dist",
            "--spec",
            f"{FAULTS}/live-docs.toml",
            "--data",
            f"{FAULTS}/src/data",
            "--base",
            "/store-orders",
        ),
    ),
    (
        "skills/live-docs-check/examples/shape.md",
        ("check", "--site", f"{SHAPE}/dist", "--spec", f"{SHAPE}/live-docs.toml", "--base", "/store-orders"),
    ),
]
PROJECTS = [
    ("skills/live-docs-publish/examples/pages-ready.md", "pages-ready"),
    ("skills/live-docs-publish/examples/pages-faults.md", "pages-faults"),
    ("skills/live-docs-publish/examples/pages-other-use.md", "pages-other-use"),
]
PAGES = ("pages", "--root", ".")


def _run(args: tuple[str, ...], folder: Path = PLUGIN) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "ui_docs", *args],
        cwd=folder,
        env={**os.environ, "PYTHONPATH": str(PLUGIN / "src"), "COLUMNS": "100"},
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def _block(example: str, args: tuple[str, ...], done: subprocess.CompletedProcess[str]) -> tuple[str, list[str]]:
    wanted = [
        f"# Example: `python3 -m ui_docs {' '.join(args)}`",
        f"```text\n{done.stdout.rstrip()}\n```",
        f"Exit code: {done.returncode}.",
    ]
    return (PLUGIN / example).read_text(encoding="utf-8"), wanted


@pytest.mark.parametrize(("example", "args"), RUNS)
def test_an_example_holds_the_real_output_of_the_command(example: str, args: tuple[str, ...]) -> None:
    text, wanted = _block(example, args, _run(args))
    assert [part for part in wanted if part not in text] == []


@pytest.mark.parametrize(("example", "overlay"), PROJECTS)
def test_an_example_of_pages_holds_the_real_output_for_its_project(example: str, overlay: str, tmp_path: Path) -> None:
    text, wanted = _block(example, PAGES, _run(PAGES, project(tmp_path, overlay)))
    assert [part for part in wanted if part not in text] == []


def test_the_package_runs_with_its_name_and_names_each_command() -> None:
    done = _run(("--help",))
    assert done.returncode == 0
    assert done.stdout.startswith("usage: python3 -m ui_docs ")
    assert all(name in done.stdout for name in ("sources", "spec", "blocks", "check", "pages"))


def test_each_example_file_of_a_skill_has_a_run() -> None:
    files = {str(path.relative_to(PLUGIN)) for path in PLUGIN.glob("skills/*/examples/*.md")}
    assert files == {example for example, _ in [*RUNS, *PROJECTS]}


def test_a_wrong_path_is_exit_2_with_a_message() -> None:
    done = _run(("sources", "--root", "tests/fixtures/none"))
    assert done.returncode == 2
    assert (
        done.stderr == f"docs: {PLUGIN / 'tests/fixtures/none'} is not a folder\n" or "is not a folder" in done.stderr
    )


def test_the_css_of_the_layout_reference_passes_the_check_of_the_site_css(tmp_path: Path) -> None:
    page = (PLUGIN / "skills/live-docs/references/layout.md").read_text(encoding="utf-8")
    blocks = re.findall(r"^```css\n(.*?)^```", page, re.MULTILINE | re.DOTALL)
    assert len(blocks) == 4
    (tmp_path / "site.css").write_text("\n".join(blocks), encoding="utf-8")
    assert [finding.message for finding in shape_css.check(tmp_path)] == []
    assert sum(block.count("-toggle']") for block in blocks) == 3
    assert sum(block.count("[data-ui-app-nav]") for block in blocks) == 1
    assert sum(block.count("[aria-pressed='true']") for block in blocks) >= 2
