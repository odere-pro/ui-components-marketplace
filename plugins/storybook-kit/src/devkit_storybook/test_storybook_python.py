from __future__ import annotations

import runpy
import sys
from pathlib import Path

import pytest

import devkit_storybook

pytestmark = pytest.mark.req("SK-02")

START = str(Path(devkit_storybook.__file__))


@pytest.mark.parametrize("version", [(3, 9, 6), (3, 10, 0)])
def test_an_old_python_gets_a_message_and_exit_2(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], version: tuple[int, int, int]
) -> None:
    monkeypatch.setattr(sys, "version_info", version)
    with pytest.raises(SystemExit) as stopped:
        runpy.run_path(START, run_name="devkit_storybook")
    assert stopped.value.code == 2
    found = ".".join(str(part) for part in version[:2])
    assert capsys.readouterr().err == f"devkit_storybook needs Python 3.11 or newer. This python3 is {found}.\n"


@pytest.mark.parametrize("version", [(3, 11, 0), (3, 14, 1)])
def test_a_new_python_starts(monkeypatch: pytest.MonkeyPatch, version: tuple[int, int, int]) -> None:
    monkeypatch.setattr(sys, "version_info", version)
    assert runpy.run_path(START, run_name="devkit_storybook")["OLDEST"] == (3, 11)
