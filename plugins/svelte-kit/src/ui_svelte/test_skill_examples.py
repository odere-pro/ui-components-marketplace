from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("SS-10")

PLUGIN = Path(__file__).resolve().parents[2]
RUNS = [
    ("skills/svelte-setup/examples/facts-before.md", "ui_svelte.facts", ("--root", "tests/fixtures/shop-faults")),
    ("skills/svelte-setup/examples/facts-after.md", "ui_svelte.facts", ("--root", "tests/fixtures/shop-clean")),
    (
        "skills/svelte-build/examples/audit.md",
        "ui_svelte.audit",
        ("--root", "tests/fixtures/shop-clean", "--file", "src/routes/+page.svelte"),
    ),
    ("skills/svelte-compose/examples/audit.md", "ui_svelte.audit", ("--root", "tests/fixtures/shop-clean")),
    (
        "skills/svelte-theme/examples/theme-faults.md",
        "ui_svelte.theme",
        ("--root", "tests/fixtures/shop-faults", "--css", "src/styles/theme.css"),
    ),
    (
        "skills/svelte-theme/examples/theme-pass.md",
        "ui_svelte.theme",
        ("--root", "tests/fixtures/shop-clean", "--css", "src/styles/theme.css"),
    ),
    ("skills/svelte-review/examples/audit.md", "ui_svelte.audit", ("--root", "tests/fixtures/shop-faults")),
    ("skills/svelte-review/examples/facts.md", "ui_svelte.facts", ("--root", "tests/fixtures/shop-faults")),
    ("skills/svelte-test/examples/facts.md", "ui_svelte.facts", ("--root", "tests/fixtures/shop-clean")),
    ("skills/svelte-debug/examples/facts.md", "ui_svelte.facts", ("--root", "tests/fixtures/shop-faults")),
    (
        "skills/svelte-debug/examples/audit.md",
        "ui_svelte.audit",
        ("--root", "tests/fixtures/shop-faults", "--file", "src/routes/+page.svelte"),
    ),
    ("skills/svelte-upgrade/examples/facts.md", "ui_svelte.facts", ("--root", "tests/fixtures/shop-mixed")),
]
PAGES = [
    ("skills/svelte-build/examples/states.md", "shop-clean/src/routes/+page.svelte"),
    ("skills/svelte-compose/examples/screen.md", "shop-clean/src/routes/stores/+page.svelte"),
    ("skills/svelte-test/examples/page-test.md", "shop-clean/tests/orders.spec.ts"),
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
