from __future__ import annotations

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("SK-18")

PLUGIN = Path(__file__).resolve().parents[2]
SKILLS = sorted(path.parent for path in PLUGIN.glob("skills/*/SKILL.md"))
README = (PLUGIN / "README.md").read_text(encoding="utf-8")
PLUGIN_FORM = "PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m "
ONLY_IN_THE_KIT = ("uv run", "devkit_lints", "agent team", "task commands", "agentic-dev-kit")
COMMAND = re.compile(r"if __name__ == \"__main__\":")


@pytest.mark.parametrize("skill", SKILLS, ids=lambda path: path.name)
@pytest.mark.parametrize("page", ["SKILL.md", "README.md"])
def test_a_skill_names_nothing_that_only_a_different_marketplace_has(skill: Path, page: str) -> None:
    text = (skill / page).read_text(encoding="utf-8")
    assert [term for term in ONLY_IN_THE_KIT if term in text] == []


@pytest.mark.parametrize("skill", SKILLS, ids=lambda path: path.name)
def test_a_skill_gives_the_command_that_runs_from_the_plugin_folder(skill: Path) -> None:
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    assert f"- Run `{PLUGIN_FORM}devkit_storybook.facts`." in text


def test_the_guide_names_each_skill_and_each_command() -> None:
    modules = sorted(PLUGIN.glob("src/devkit_storybook/*.py"))
    commands = [p.stem for p in modules if p.stem[:5] != "test_" and COMMAND.search(p.read_text(encoding="utf-8"))]
    assert [skill.name for skill in SKILLS if f"](skills/{skill.name}/README.md)" not in README] == []
    assert [name for name in commands if f"`python3 -m devkit_storybook.{name}`" not in README] == []
    assert f"{len(SKILLS)} skills and {len(commands)} commands" in README


def test_the_guide_gives_the_install_line_of_this_marketplace() -> None:
    assert "claude plugin marketplace add odere-pro/ui-components-marketplace\n" in README
    assert "claude plugin install storybook-kit@ui-components-marketplace --scope project\n" in README


@pytest.mark.parametrize("name", ["storybook-audit", "storybook-config", "storybook-stories"])
def test_the_near_skills_name_the_skill_that_plans(name: str) -> None:
    assert "`storybook-design`" in (PLUGIN / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
