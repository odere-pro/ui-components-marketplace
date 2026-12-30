from __future__ import annotations

import re
from collections.abc import Iterator
from typing import Any

from ui_docs.files import Lines
from ui_docs.workflow import NotRead, parse

DEPLOYS = ("actions/deploy-pages", "peaceiris/actions-gh-pages", "JamesIves/github-pages-deploy-action")
USES = re.compile(r"^[ \t]*(?:-[ \t]*)?uses:[ \t]*['\"]?([^\s'\"#]+)", re.M)
PAGES = re.compile(rf"^[ \t]*(?:-[ \t]*)?uses:[ \t]*['\"]?(?:actions/upload-pages-artifact|{'|'.join(DEPLOYS)})@", re.M)
PIN = re.compile(r"@[0-9a-f]{40}")
LOCAL = ("./", "docker://")
WRITE = ("pages", "id-token")
QUIET = frozenset({"workflow_dispatch"})
Fault = tuple[str, int, str]


def deploys(text: str) -> bool:
    return PAGES.search(text) is not None


def _line(text: str, pattern: str) -> int:
    hit = re.search(pattern, text, re.M)
    return Lines(text).line(hit.start()) if hit else 1


def _triggers(flow: dict[str, Any]) -> dict[str, Any]:
    found = flow.get("on", "")
    if isinstance(found, dict):
        return found
    return dict.fromkeys(found if isinstance(found, list) else [found] if found else [], "")


def _main_only(triggers: dict[str, Any]) -> bool:
    loud = {name: value for name, value in triggers.items() if name not in QUIET}
    for name, value in loud.items():
        branches = value.get("branches") if isinstance(value, dict) else None
        if name not in {"push", "workflow_run"} or branches not in (["main"], "main"):
            return False
    return bool(loud)


def _jobs(flow: dict[str, Any]) -> dict[str, dict[str, Any]]:
    found = flow.get("jobs")
    return {name: job for name, job in found.items() if isinstance(job, dict)} if isinstance(found, dict) else {}


def _deploy(job: dict[str, Any]) -> bool:
    steps = job.get("steps")
    used = [str(step.get("uses", "")) for step in steps if isinstance(step, dict)] if isinstance(steps, list) else []
    return any(name.startswith(DEPLOYS) for name in used)


def _granted(value: object) -> list[str]:
    if value == "write-all":
        return list(WRITE)
    return [name for name in WRITE if value.get(name) == "write"] if isinstance(value, dict) else []


def _each(names: list[str], lead: str = "") -> str:
    return " and ".join(f"{lead}{name}: write" for name in names)


def _rights(text: str, flow: dict[str, Any]) -> Iterator[Fault]:
    top = _granted(flow.get("permissions"))
    if top:
        them = "it" if len(top) == 1 else "them"
        yield (
            "PG-04",
            _line(text, r"^permissions:"),
            f"the whole workflow has {_each(top)}: give {them} to the deploy job only",
        )
    for name, job in _jobs(flow).items():
        have, line = _granted(job.get("permissions")), _line(text, rf"^[ \t]+{re.escape(name)}:")
        lost = [right for right in WRITE if right not in have]
        if _deploy(job) and lost:
            yield "PG-04", line, f"the job {name} has {_each(lost, 'no ')} of its own"
        elif not _deploy(job) and have:
            yield "PG-04", line, f"the job {name} has {_each(have)}, and only the deploy job needs it"


def _branch(text: str, flow: dict[str, Any]) -> Iterator[Fault]:
    triggers = _triggers(flow)
    if not {"pull_request", "workflow_run"} & set(triggers):
        why = "so a change has no check before the merge"
        yield "PG-02", _line(text, r"^['\"]?on['\"]?:"), f"the workflow does not run on a pull request, {why}"
    jobs = {name: job for name, job in _jobs(flow).items() if _deploy(job)}
    if not jobs:
        yield "PG-03", 1, f"the workflow has no job that uses {DEPLOYS[0]}"
    for name, job in jobs.items():
        if "main" not in str(job.get("if", "")) and not _main_only(triggers):
            line = _line(text, rf"^[ \t]+{re.escape(name)}:")
            yield "PG-03", line, f"the job {name} can deploy from a branch that is not main"


def _pins(text: str) -> Iterator[Fault]:
    lines = Lines(text)
    for hit in USES.finditer(text):
        name = hit[1]
        if not name.startswith(LOCAL) and not PIN.fullmatch(name[name.rfind("@") :]):
            yield "PG-05", lines.line(hit.start(1)), f"the action {name} has no pin on a full commit"


def faults(text: str) -> list[Fault]:
    try:
        flow = parse(text)
    except NotRead as exc:
        return [("PG-09", 1, f"code cannot read the workflow: {exc}")]
    return [*_branch(text, flow), *_rights(text, flow), *_pins(text)]
