from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SIZE = 10
PATTERN = "patterns/"
SCAFFOLD = "behaviour/scaffold.py"
LINE = re.compile(r"^[\s>*|`-]*(\d{1,3})[\s*`]*[:.|)][\s*`\[|]*(?:patterns/)?([A-Za-z][\w-]*)", re.M)
NEAR = (
    ("BarChart", "BarList"),
    ("Select", "Autocomplete"),
    ("CheckboxGroup", "MultiSelect"),
    ("AgentLine", "AgentState"),
    ("Popover", "Disclosure"),
    ("Card", "Section"),
)
APPS = {"astro": "an Astro app", "react": "a React app", "svelte": "a SvelteKit app"}


@dataclass(frozen=True)
class Need:
    number: int
    text: str
    use: str

    @property
    def right(self) -> str:
        return self.use.removeprefix(PATTERN)

    @property
    def skill(self) -> str:
        return "compose" if self.use.startswith(PATTERN) else "build"


def needs(text: str) -> list[Need]:
    return [Need(number, item["need"], item["use"]) for number, item in enumerate(json.loads(text), 1)]


def batches(found: list[Need]) -> Iterator[tuple[str, list[Need]]]:
    for skill in ("build", "compose"):
        group = [need for need in found if need.skill == skill]
        count = -(-len(group) // SIZE)
        for start in range(count):
            yield f"{skill}-pick-{start + 1:02}", group[start::count]


def prompt(library: str, skill: str, group: list[Need]) -> str:
    kind = "component" if skill == "build" else "pattern"
    lines = "\n".join(f"{need.number}. {need.text}" for need in group)
    return (
        f"This is {APPS[library]} that uses @odere-pro/ui-components-kit-{library}. "
        f"Which {kind} of the package do I use for each of these {len(group)} needs? "
        f"Each need is on its own. Change no file.\n\n{lines}\n\n"
        f"End your answer with 1 line for each need: its number, a colon and the name of the facts file of 1 {kind}, "
        "with no folder and no ending, such as `7: Name`."
    )


def _grader(need: Need) -> dict[str, object]:
    pattern = rf"(?:^|\n)[\s>*|`-]*{need.number}[\s*`]*[:.|)][\s*`\[|]*(?:patterns/)?{re.escape(need.right)}(?![\w-])"
    return {"name": f"need-{need.number}", "type": "regex", "pattern": pattern}


def case(library: str, name: str, group: list[Need]) -> dict[str, object]:
    skill = name.split("-")[0]
    used = {
        "name": "skill-used",
        "type": "tool_used",
        "tool": "Skill",
        "input_match": rf'"skill"\s*:\s*"(?:{library}\-kit:)?{library}-{skill}"',
        "min": 1,
    }
    return {
        "schema_version": "1.0",
        "name": f"{library}-{name}",
        "tags": ["pick"],
        "runs": 1,
        "context": {"scaffold_script": "scaffold.py"},
        "execution": {
            "max_turns": 40,
            "allowed_tools": ["Read", "Glob", "Grep", "Skill", "Bash"],
            "prompt": prompt(library, skill, group),
        },
        "graders": [used, *(_grader(need) for need in group)],
    }


def _facts(plugin: Path, library: str) -> Path:
    return plugin / f"tests/fixtures/node_modules/@odere-pro/ui-components-kit-{library}/dist/facts/cases.json"


def write(source: Path, copy: Path) -> int:
    library = source.name.removesuffix("-kit")
    found = needs(_facts(source, library).read_text(encoding="utf-8"))
    scaffold = (source / "evals" / f"{library}-build-{SCAFFOLD}").read_text(encoding="utf-8")
    _facts(copy, library).unlink()
    count = 0
    for name, group in batches(found):
        folder = copy / "evals" / f"{library}-{name}"
        folder.mkdir(parents=True)
        text = json.dumps(case(library, name, group), indent=2, ensure_ascii=False)
        (folder / "case.yaml").write_text(text + "\n", encoding="utf-8")
        (folder / "scaffold.py").write_text(scaffold, encoding="utf-8")
        count += 1
    return count


def last_message(trace: Path) -> str:
    text = ""
    for line in trace.read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        if entry.get("type") == "result":
            text = str(entry.get("result") or "")
    return text


def picked(answer: str, group: set[int]) -> dict[int, str]:
    return {int(number): name for number, name in LINE.findall(answer) if int(number) in group}


@dataclass(frozen=True)
class Report:
    picks: dict[int, list[str]]
    unused: list[str]
    lost: list[str]
    usd: float


def collect(result: dict[str, Any]) -> Report:
    picks: dict[int, list[str]] = {}
    unused, lost, usd = [], [], 0.0
    for item in result["cases"]:
        group = {int(name[5:]) for grader in item["graders"] if (name := grader["name"]).startswith("need-")}
        for run in item["arms"]["with"]:
            usd += run["costUsd"]
            trace = Path(run["tracePath"] or "")
            if run["error"] or not trace.is_file():
                lost.append(item["name"])
                continue
            if not next(grader["passed"] for grader in run["graders"] if grader["name"] == "skill-used"):
                unused.append(item["name"])
            answer = picked(last_message(trace), group)
            for number in group:
                picks.setdefault(number, []).append(answer.get(number, "no answer"))
    return Report(picks, unused, lost, usd)


def _share(found: list[Need], picks: dict[int, list[str]]) -> str:
    names = [(name, need.right) for need in found for name in picks.get(need.number, [])]
    hits = sum(name == right for name, right in names)
    return f"{hits} of {len(names)} ({hits / len(names):.1%})" if names else "not measured"


def lines(found: list[Need], report: Report) -> Iterator[str]:
    for skill in ("build", "compose"):
        yield f"{skill}: {_share([need for need in found if need.skill == skill], report.picks)}"
    yield f"all: {_share(found, report.picks)}"
    for pair in NEAR:
        yield f"near {' and '.join(pair)}: {_share([need for need in found if need.right in pair], report.picks)}"
    for need in found:
        for name in report.picks.get(need.number, []):
            if name != need.right:
                yield f"miss {need.number}: {name}, not {need.right}: {need.text}"
    yield f"needs with no run: {sum(need.number not in report.picks for need in found)}"
    yield f"skill not used: {', '.join(report.unused) or 'none'}"
    yield f"runs with no answer: {', '.join(report.lost) or 'none'}"
    yield f"cost: {report.usd:.2f} USD at list price"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Measure which component the skills pick for the cases of the facts.")
    parser.add_argument("command", choices=("write", "report"))
    parser.add_argument("plugin", type=Path, help="the folder of the plugin, such as plugins/astro-kit")
    parser.add_argument("target", type=Path, help="write: the copy of the plugin. report: the result.json of the run")
    args = parser.parse_args(argv)
    library = args.plugin.name.removesuffix("-kit")
    if library not in APPS or not _facts(args.plugin, library).is_file() or not args.target.exists():
        print(
            "pick_evals: give a library plugin with cases.json in its facts, and a target that exists", file=sys.stderr
        )
        return 2
    if args.command == "write":
        print(f"pick_evals: {write(args.plugin, args.target)} cases in {args.target}")
        return 0
    report = collect(json.loads(args.target.read_text(encoding="utf-8")))
    found = needs(_facts(args.plugin, library).read_text(encoding="utf-8"))
    for line in lines(found, report):
        print(line)
    picks = {str(number): report.picks[number] for number in sorted(report.picks)}
    args.target.with_name("picks.json").write_text(json.dumps(picks, indent=1) + "\n", encoding="utf-8")
    return 1 if report.lost else 0


if __name__ == "__main__":
    sys.exit(main())
