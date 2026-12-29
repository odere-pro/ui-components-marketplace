from __future__ import annotations

import runpy
import sys
from pathlib import Path

import pytest

import ui_docs

pytestmark = pytest.mark.req("DK-00")

START = str(Path(ui_docs.__file__))


@pytest.mark.parametrize("version", [(3, 9, 6), (3, 10, 0)])
def test_an_old_python_gets_a_message_and_exit_2(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], version: tuple[int, int, int]
) -> None:
    monkeypatch.setattr(sys, "version_info", version)
    with pytest.raises(SystemExit) as stopped:
        runpy.run_path(START, run_name="ui_docs")
    assert stopped.value.code == 2
    found = ".".join(str(part) for part in version[:2])
    assert capsys.readouterr().err == f"ui_docs needs Python 3.11 or newer. This python3 is {found}.\n"


@pytest.mark.parametrize("version", [(3, 11, 0), (3, 14, 1)])
def test_a_new_python_starts(monkeypatch: pytest.MonkeyPatch, version: tuple[int, int, int]) -> None:
    monkeypatch.setattr(sys, "version_info", version)
    assert runpy.run_path(START, run_name="ui_docs")["OLDEST"] == (3, 11)


def test_the_package_starts_its_command_line(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["ui_docs", "--help"])
    with pytest.raises(SystemExit) as stopped:
        runpy.run_path(str(Path(START).with_name("__main__.py")), run_name="__main__")
    assert stopped.value.code == 0
    assert capsys.readouterr().out.startswith("usage: python3 -m ui_docs ")
