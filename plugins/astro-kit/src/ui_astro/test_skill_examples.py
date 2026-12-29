from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("AS-10")

PLUGIN = Path(__file__).resolve().parents[2]
RUNS = [
    ("skills/astro-setup/examples/facts-before.md", "ui_astro.facts", ("--root", "tests/fixtures/shop-faults")),
    ("skills/astro-setup/examples/facts-after.md", "ui_astro.facts", ("--root", "tests/fixtures/shop-clean")),
    (
        "skills/astro-build/examples/audit.md",
        "ui_astro.audit",
        ("--root", "tests/fixtures/shop-clean", "--file", "src/pages/index.astro"),
    ),
    ("skills/astro-compose/examples/audit.md", "ui_astro.audit", ("--root", "tests/fixtures/shop-clean")),
    (
        "skills/astro-theme/examples/theme-faults.md",
        "ui_astro.theme",
        ("--root", "tests/fixtures/shop-faults", "--css", "src/styles/theme.css"),
    ),
    (
        "skills/astro-theme/examples/theme-pass.md",
        "ui_astro.theme",
        ("--root", "tests/fixtures/shop-clean", "--css", "src/styles/theme.css"),
    ),
    ("skills/astro-check/examples/audit.md", "ui_astro.audit", ("--root", "tests/fixtures/shop-faults")),
    ("skills/astro-check/examples/facts.md", "ui_astro.facts", ("--root", "tests/fixtures/shop-faults")),
    ("skills/astro-test/examples/facts.md", "ui_astro.facts", ("--root", "tests/fixtures/shop-clean")),
    ("skills/astro-debug/examples/facts.md", "ui_astro.facts", ("--root", "tests/fixtures/shop-faults")),
    (
        "skills/astro-debug/examples/audit.md",
        "ui_astro.audit",
        ("--root", "tests/fixtures/shop-faults", "--file", "src/pages/index.astro"),
    ),
    ("skills/astro-docs/examples/sources.md", "ui_astro.docs", ("sources", "--root", "tests/fixtures/docs-orders")),
    (
        "skills/astro-docs/examples/check.md",
        "ui_astro.docs",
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
    ("skills/astro-upgrade/examples/facts.md", "ui_astro.facts", ("--root", "tests/fixtures/shop-mixed")),
]
PAGES = [
    ("skills/astro-build/examples/states.md", "shop-clean/src/pages/index.astro"),
    ("skills/astro-compose/examples/screen.md", "shop-clean/src/pages/stores.astro"),
    ("skills/astro-test/examples/page-test.md", "shop-clean/tests/orders.spec.ts"),
]


@pytest.mark.parametrize(("example", "module", "args"), RUNS)
def test_an_example_holds_the_real_output_of_the_command(example: str, module: str, args: tuple[str, ...]) -> None:
    done = subprocess.run(
        [sys.executable, "-m", module, *args],
        cwd=PLUGIN,
        env={**os.environ, "PYTHONPATH": str(PLUGIN / "src"), "COLUMNS": "100"},
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    text = (PLUGIN / example).read_text(encoding="utf-8")
    assert f"```text\n{done.stdout.rstrip()}\n```" in text
    assert f"Exit code: {done.returncode}." in text


@pytest.mark.parametrize(("example", "source"), PAGES)
def test_an_example_page_is_the_page_that_the_commands_check(example: str, source: str) -> None:
    page = (PLUGIN / "tests/fixtures" / source).read_text(encoding="utf-8")
    assert f"\n{page}```\n" in (PLUGIN / example).read_text(encoding="utf-8")
