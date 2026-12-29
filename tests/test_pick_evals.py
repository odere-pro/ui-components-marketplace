from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any

import pytest

from pick_evals import NEAR, main

pytestmark = pytest.mark.req("MP-02")

ROOT = Path(__file__).resolve().parents[1]
LIBRARIES = ("astro", "react", "svelte")
Capture = pytest.CaptureFixture[str]


def _source(library: str) -> Path:
    return ROOT / "plugins" / f"{library}-kit"


def _facts(library: str) -> Path:
    return Path(f"tests/fixtures/node_modules/@odere-pro/ui-components-kit-{library}/dist/facts")


def _needs() -> list[dict[str, Any]]:
    loaded: list[dict[str, Any]] = json.loads((_source("astro") / _facts("astro") / "cases.json").read_text("utf-8"))
    return loaded


def _copy(library: str, folder: Path) -> Path:
    copy = folder / f"{library}-kit"
    shutil.copytree(_source(library) / _facts(library), copy / _facts(library))
    return copy


def _cases(copy: Path) -> list[dict[str, Any]]:
    return [json.loads(path.read_text("utf-8")) for path in sorted(copy.glob("evals/*/case.yaml"))]


@pytest.mark.parametrize("library", LIBRARIES)
def test_each_need_is_in_1_case_and_no_run_can_read_the_answers(library: str, tmp_path: Path) -> None:
    copy = _copy(library, tmp_path)
    assert main(["write", str(_source(library)), str(copy)]) == 0
    assert list(copy.rglob("cases.json")) == []
    found = [
        (grader["name"], case["name"].rsplit("-", 2)[0])
        for case in _cases(copy)
        for grader in case["graders"]
        if grader["name"] != "skill-used"
    ]
    wanted = [
        (f"need-{number}", f"{library}-{'compose' if need['use'].startswith('patterns/') else 'build'}")
        for number, need in enumerate(_needs(), 1)
    ]
    assert sorted(found) == sorted(wanted)
    for case in _cases(copy):
        assert (copy / "evals" / case["name"] / "scaffold.py").is_file()


def test_a_case_asks_for_the_needs_and_does_not_name_an_answer(tmp_path: Path) -> None:
    copy = _copy("astro", tmp_path)
    main(["write", str(_source("astro")), str(copy)])
    asked = "\n".join(case["execution"]["prompt"] for case in _cases(copy))
    for number, need in enumerate(_needs(), 1):
        assert f"\n{number}. {need['need']}\n" in asked
    names = {need["use"] for need in _needs() if re.search(r"[a-z][A-Z]", need["use"])}
    assert [name for name in names if re.search(rf"\b{name}\b", asked)] == []


def _grader(copy: Path, number: int) -> re.Pattern[str]:
    graders = [grader for case in _cases(copy) for grader in case["graders"] if grader["name"] == f"need-{number}"]
    return re.compile(graders[0]["pattern"])


@pytest.mark.parametrize(
    "line", ["27: BarList", "- **27**: `BarList`", "| 27 | BarList |", "27. BarList", "27: `BarList`."]
)
def test_a_check_takes_the_right_name_in_each_form(line: str, tmp_path: Path) -> None:
    copy = _copy("astro", tmp_path)
    main(["write", str(_source("astro")), str(copy)])
    assert _grader(copy, 27).search(f"The picks:\n{line}\n")


@pytest.mark.parametrize("line", ["27: BarChart", "127: BarList", "27: BarListing", "28: BarList", "BarList for 27"])
def test_a_check_refuses_each_other_answer(line: str, tmp_path: Path) -> None:
    copy = _copy("astro", tmp_path)
    main(["write", str(_source("astro")), str(copy)])
    assert _grader(copy, 27).search(f"The picks:\n{line}\n") is None


def _run(folder: Path, name: str, answer: str | None, numbers: list[int], used: bool = True) -> dict[str, Any]:
    trace = folder / f"{name}.jsonl"
    if answer is not None:
        entries: list[dict[str, Any]] = [{"type": "assistant"}, {"type": "result", "result": answer}]
        trace.write_text("\n".join(json.dumps(entry) for entry in entries), "utf-8")
    run = {
        "costUsd": 0.25,
        "tracePath": str(trace),
        "error": None,
        "graders": [{"name": "skill-used", "passed": used}],
    }
    graders = [{"name": "skill-used"}, *({"name": f"need-{number}"} for number in numbers)]
    return {"name": name, "graders": graders, "arms": {"with": [run]}}


def _report(folder: Path, cases: list[dict[str, Any]]) -> tuple[int, Path]:
    result = folder / "result.json"
    result.write_text(json.dumps({"cases": cases}), "utf-8")
    return main(["report", str(_source("astro")), str(result)]), result


def test_the_report_gives_the_rate_each_miss_and_the_near_pairs(tmp_path: Path, capsys: Capture) -> None:
    build = _run(
        tmp_path,
        "astro-build-pick-01",
        "I read it.\n\n27: BarChart\n- **28**: `BarList`\n29: BarChart",
        [27, 28, 29, 30],
    )
    compose = _run(tmp_path, "astro-compose-pick-01", "161: patterns/agent-chat", [161], used=False)
    code, result = _report(tmp_path, [build, compose])
    out = capsys.readouterr().out.splitlines()
    assert code == 0
    assert out[:3] == ["build: 2 of 4 (50.0%)", "compose: 1 of 1 (100.0%)", "all: 3 of 5 (60.0%)"]
    assert "near BarChart and BarList: 2 of 4 (50.0%)" in out
    assert "near Card and Section: not measured" in out
    assert [line.split(": ")[0:2] for line in out if line.startswith("miss")] == [
        ["miss 27", "BarChart, not BarList"],
        ["miss 30", "no answer, not BarChart"],
    ]
    assert out[-4:] == [
        "needs with no run: 165",
        "skill not used: astro-compose-pick-01",
        "runs with no answer: none",
        "cost: 0.50 USD at list price",
    ]
    assert json.loads(result.with_name("picks.json").read_text("utf-8"))["27"] == ["BarChart"]


def test_a_run_with_no_answer_is_not_a_pass(tmp_path: Path, capsys: Capture) -> None:
    code, _ = _report(tmp_path, [_run(tmp_path, "astro-build-pick-01", None, [1, 2])])
    out = capsys.readouterr().out.splitlines()
    assert (code, out[0]) == (1, "build: not measured")
    assert "runs with no answer: astro-build-pick-01" in out


def test_a_plugin_with_no_cases_or_a_lost_target_is_bad_input(tmp_path: Path, capsys: Capture) -> None:
    assert main(["write", str(ROOT / "plugins" / "storybook-kit"), str(tmp_path)]) == 2
    assert main(["report", str(_source("astro")), str(tmp_path / "no.json")]) == 2
    assert capsys.readouterr().out == ""


def test_the_near_pairs_are_in_the_cases() -> None:
    assert {name for pair in NEAR for name in pair} <= {need["use"] for need in _needs()}
