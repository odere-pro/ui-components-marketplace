from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("RS-10")

PLUGIN = Path(__file__).resolve().parents[2]
RUNS = [
    ("skills/react-setup/examples/facts-before.md", "ui_react.facts", ("--root", "tests/fixtures/shop-faults")),
    ("skills/react-setup/examples/facts-after.md", "ui_react.facts", ("--root", "tests/fixtures/shop-clean")),
    (
        "skills/react-build/examples/audit.md",
        "ui_react.audit",
        ("--root", "tests/fixtures/shop-clean", "--file", "src/pages/Orders.tsx"),
    ),
    ("skills/react-compose/examples/audit.md", "ui_react.audit", ("--root", "tests/fixtures/shop-clean")),
    (
        "skills/react-theme/examples/theme-faults.md",
        "ui_react.theme",
        ("--root", "tests/fixtures/shop-faults", "--css", "src/styles/theme.css"),
    ),
    (
        "skills/react-theme/examples/theme-pass.md",
        "ui_react.theme",
        ("--root", "tests/fixtures/shop-clean", "--css", "src/styles/theme.css"),
    ),
    ("skills/react-review/examples/audit.md", "ui_react.audit", ("--root", "tests/fixtures/shop-faults")),
    ("skills/react-review/examples/facts.md", "ui_react.facts", ("--root", "tests/fixtures/shop-faults")),
    ("skills/react-test/examples/facts.md", "ui_react.facts", ("--root", "tests/fixtures/shop-clean")),
    ("skills/react-debug/examples/facts.md", "ui_react.facts", ("--root", "tests/fixtures/shop-faults")),
    (
        "skills/react-debug/examples/audit.md",
        "ui_react.audit",
        ("--root", "tests/fixtures/shop-faults", "--file", "src/pages/Orders.tsx"),
    ),
    ("skills/react-upgrade/examples/facts.md", "ui_react.facts", ("--root", "tests/fixtures/shop-mixed")),
]
PAGES = [
    ("skills/react-build/examples/states.md", "shop-clean/src/pages/Orders.tsx"),
    ("skills/react-build/examples/states.md", "shop-clean/src/pages/blocks.module.css"),
    ("skills/react-compose/examples/screen.md", "shop-clean/src/pages/Stores.tsx"),
    ("skills/react-setup/examples/facts-after.md", "shop-clean/vite.config.ts"),
    ("skills/react-test/examples/page-test.md", "shop-clean/tests/orders.spec.ts"),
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
