from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("DK-10")

PLUGIN = Path(__file__).resolve().parents[2]
RUNS = [
    ("skills/live-docs/examples/sources.md", ("sources", "--root", "tests/fixtures/docs-orders")),
    (
        "skills/live-docs/examples/check.md",
        (
            "check",
            "--site",
            "tests/fixtures/docs-faults/web/dist",
            "--data",
            "tests/fixtures/docs-faults/web/src/data",
            "--base",
            "/store-orders",
        ),
    ),
]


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


@pytest.mark.parametrize(("example", "args"), RUNS)
def test_an_example_holds_the_real_output_of_the_command(example: str, args: tuple[str, ...]) -> None:
    done = _run(args)
    text = (PLUGIN / example).read_text(encoding="utf-8")
    assert f"# Example: `python3 -m ui_docs {' '.join(args)}`" in text
    assert f"```text\n{done.stdout.rstrip()}\n```" in text
    assert f"Exit code: {done.returncode}." in text


def test_the_package_runs_with_its_name_and_names_each_command() -> None:
    done = _run(("--help",))
    assert done.returncode == 0
    assert done.stdout.startswith("usage: python3 -m ui_docs ")
    assert "sources" in done.stdout
    assert "check" in done.stdout


def test_a_wrong_path_is_exit_2_with_a_message() -> None:
    done = _run(("sources", "--root", "tests/fixtures/none"))
    assert done.returncode == 2
    assert (
        done.stderr == f"docs: {PLUGIN / 'tests/fixtures/none'} is not a folder\n" or "is not a folder" in done.stderr
    )
