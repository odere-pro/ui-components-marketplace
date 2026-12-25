from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import pytest

FIXTURES = Path(__file__).resolve().parents[2] / "tests" / "fixtures"
Write = Callable[[dict[str, str]], Path]
Run = Callable[..., tuple[int, list[str]]]


def put(root: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def package(version: str, needs: dict[str, str] | None = None) -> str:
    return json.dumps({"version": version, "dependencies": needs or {}})


@pytest.fixture
def fixtures() -> Path:
    return FIXTURES


@pytest.fixture
def bare(tmp_path: Path) -> Write:
    return lambda files: put(tmp_path, files)


@pytest.fixture
def app(tmp_path: Path) -> Write:
    (tmp_path / "node_modules").symlink_to(FIXTURES / "node_modules", target_is_directory=True)
    return lambda files: put(tmp_path, files)
