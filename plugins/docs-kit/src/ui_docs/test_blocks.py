from __future__ import annotations

from pathlib import Path

import pytest

from ui_docs import cli as docs
from ui_docs.blocks import BLOCKS, SECTION_BLOCKS
from ui_docs.conftest import Write

pytestmark = pytest.mark.req("DK-04")

Capture = pytest.CaptureFixture[str]
FACTS = "node_modules/@odere-pro/ui-components-kit-svelte/dist/facts"
PACKAGE = "node_modules/@odere-pro/ui-components-kit-svelte/package.json"


def _blocks(root: Path, capsys: Capture) -> tuple[int, list[str]]:
    code = docs.main(["blocks", "--root", str(root)])
    return code, capsys.readouterr().out.splitlines()


def _facts(names: set[str]) -> dict[str, str]:
    files = {f"{FACTS}/{name}.md": f"# {name}\n" for name in names}
    return {**files, f"{FACTS}/index.md": "# Index\n", PACKAGE: '{"version": "0.9.0"}'}


def _all() -> set[str]:
    return {name for block in BLOCKS for name in block.components}


def test_the_facts_of_kit_1_have_each_component_of_each_block(fixtures: Path, capsys: Capture) -> None:
    code, out = _blocks(fixtures / "docs-orders" / "web", capsys)
    assert code == 0
    assert out[:3] == [
        f"library: {name} 1.0.0, facts in ../../node_modules/{name}/dist/facts"
        for name in (f"@odere-pro/ui-components-kit-{library}" for library in ("astro", "svelte", "react"))
    ]
    assert "command-reference: FilterBar, Table, InlineCommand" in out
    assert (
        "shell: Frame, Kicker, PartNav, Popover, ProgressBar, Toc, PartMenu, SearchDialog, Button, PageFoot, Link"
        in out
    )
    assert out[-1] == "blocks: 13 blocks, 29 components, 0 not in the facts"


def test_a_component_that_an_old_version_does_not_have_is_named_with_its_block(bare: Write, capsys: Capture) -> None:
    code, out = _blocks(bare(_facts(_all() - {"PartMenu", "InlineCommand"})), capsys)
    assert code == 1
    index = f"{FACTS}/index.md:1"
    assert [line for line in out if line.startswith("BL-01")] == [
        f'BL-01 {index} the block "shell" needs the PartMenu, and the facts do not have it',
        f'BL-01 {index} the block "steps-with-commands" needs the InlineCommand, and the facts do not have it',
        f'BL-01 {index} the block "command-reference" needs the InlineCommand, and the facts do not have it',
    ]
    assert out[0] == f"library: @odere-pro/ui-components-kit-svelte 0.9.0, facts in {FACTS}"
    assert out[-1] == "blocks: 13 blocks, 29 components, 3 not in the facts"


def test_a_pattern_for_live_docs_in_the_facts_wins_over_the_list(bare: Write, capsys: Capture) -> None:
    root = bare({**_facts(_all()), f"{FACTS}/patterns/live-docs.md": "# Live docs\n"})
    code, out = _blocks(root, capsys)
    assert code == 0
    assert f"pattern: {FACTS}/patterns/live-docs.md wins over this list" in out


def test_the_app_can_be_a_folder_below_the_packages(bare: Write, capsys: Capture) -> None:
    root = bare({**_facts(_all()), "site/src/pages/index.astro": "---\n---\n"})
    code, out = _blocks(root / "site", capsys)
    assert code == 0
    assert out[0] == f"library: @odere-pro/ui-components-kit-svelte 0.9.0, facts in ../{FACTS}"


def test_a_folder_with_no_package_is_a_finding_and_not_a_pass(bare: Write, capsys: Capture) -> None:
    code, out = _blocks(bare({"README.md": "# A\n"}), capsys)
    assert code == 1
    assert out[0].startswith("BL-02 ")
    assert out[-1] == "blocks: nothing checked"


def test_each_block_has_a_need_and_the_page_blocks_are_no_section_blocks() -> None:
    assert all(block.need and block.components for block in BLOCKS)
    assert {"shell", "landing", "document-page"} == {block.name for block in BLOCKS} - SECTION_BLOCKS
    assert "PartEnd" not in _all()


@pytest.mark.req("DK-04")
def test_the_reference_of_the_skill_has_the_same_list_of_blocks() -> None:
    page = Path(__file__).resolve().parents[2] / "skills/live-docs/references/blocks.md"
    rows = [line.split("|") for line in page.read_text(encoding="utf-8").splitlines() if line.startswith("| `")]
    listed = [tuple(cell.strip() for cell in row[1:6]) for row in rows if len(row) == 7]
    assert listed == [
        (f"`{block.name}`", block.place.capitalize(), block.need, ", ".join(block.components), block.example or "None")
        for block in BLOCKS
    ]
