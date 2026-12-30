from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path

import pytest

FIXTURES = Path(__file__).resolve().parents[2] / "tests" / "fixtures"
Write = Callable[[dict[str, str]], Path]
REMOTE = '[core]\n\tbare = false\n[remote "origin"]\n\turl = {}\n\tfetch = +refs/heads/*:refs/remotes/origin/*\n'
REMOTES = (FIXTURES / "git-remotes.txt").read_text(encoding="utf-8").split()


def project(to: Path, name: str, url: str = REMOTES[0]) -> Path:
    root = to / "project"
    shutil.copytree(FIXTURES / "docs-orders", root)
    shutil.copytree(FIXTURES / name, root, dirs_exist_ok=True)
    (root / ".git").mkdir()
    (root / ".git/config").write_text(REMOTE.format(url), encoding="utf-8")
    return root


def put(root: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


@pytest.fixture
def fixtures() -> Path:
    return FIXTURES


@pytest.fixture
def bare(tmp_path: Path) -> Write:
    return lambda files: put(tmp_path, files)
