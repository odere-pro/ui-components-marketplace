from __future__ import annotations

import os
import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from ui_docs import pages_flow
from ui_docs.files import Lines, Place, plural, read, rel
from ui_docs.project import repository
from ui_docs.rule import Finding
from ui_docs.spec_file import NAME

FLOWS = Path(".github") / "workflows"
SKIP = frozenset(["node_modules", "dist", "build", "coverage", "vendor", "venv", "__pycache__"])
CONFIGS = re.compile(r"(astro|svelte|vite)\.config\.[cm]?[jt]s")
BASE = re.compile(r"""\bbase\s*:\s*(['"`])([^'"`$]*)\1""")
USER_SITE = ".github.io"
ALL = "PG-01 to PG-08"


@dataclass(frozen=True)
class Base:
    value: str
    path: Path
    line: int


def _walk(root: Path) -> Iterator[Path]:
    for here, names, files in os.walk(root):
        names[:] = sorted(name for name in names if name not in SKIP and not name.startswith("."))
        yield from (Path(here) / name for name in sorted(files))


def site_folder(root: Path) -> Path | None:
    return next((path.parent for path in _walk(root) if path.name == NAME), None)


def _base(site: Path) -> Base | None:
    for path in sorted(site.iterdir()):
        if path.is_file() and CONFIGS.fullmatch(path.name):
            text = read(path)
            hit = BASE.search(text)
            if hit:
                return Base(hit[2], path, Lines(text).line(hit.start()))
    return None


def _missing(site: Path) -> bool:
    named = any(CONFIGS.fullmatch(path.name) and "404.html" in read(path) for path in site.iterdir() if path.is_file())
    return not named and not any(path.stem == "404" for path in _walk(site))


def _folder(root: Path, site: Path) -> str:
    return rel(root, site)


def _names(text: str, folder: str) -> bool:
    return folder == "." or re.search(rf"(?<![\w./-]){re.escape(folder)}(?![\w-])", text) is not None


def _flows(root: Path, folder: str) -> tuple[list[Path], list[Finding]]:
    ours, found = [], []
    for path in sorted((root / FLOWS).glob("*.y*ml")) if (root / FLOWS).is_dir() else []:
        text = read(path)
        if not pages_flow.deploys(text):
            continue
        name = rel(root, path)
        if not _names(text, folder):
            why = f"the workflow deploys to GitHub Pages and does not name the folder {folder}: stop and ask the owner"
            found.append(Finding("PG-08", Place(name, 1), why))
            continue
        ours.append(path)
        found += [Finding(code, Place(name, line), why) for code, line, why in pages_flow.faults(text)]
    if not ours and not found:
        why = f"no workflow deploys the folder {folder} to GitHub Pages"
        found.append(Finding("PG-01", Place(FLOWS.as_posix(), 1), why))
    return ours, found


def _sub_folder(root: Path, site: Path, name: str, base: Base | None) -> Iterator[Finding]:
    wanted = "" if name.endswith(USER_SITE) else name
    if base is None:
        why = f"no config of the site has the base as text: the sub-folder is /{wanted}"
        yield Finding("PG-06", Place(_folder(root, site), 1), why)
    elif base.value.strip("/") != wanted:
        why = f"the base is {base.value}, and the repository is {name}: the sub-folder is /{wanted}"
        yield Finding("PG-06", Place(rel(root, base.path), base.line), why)


def report(root: Path, given: Path | None) -> tuple[list[str], bool]:
    site = given or site_folder(root)
    if site is None:
        lost = [f"not checked: {ALL}, because the project has no {NAME}: give --site"]
        return [*lost, "pages: 0 workflows, 0 findings, 1 check not run"], False
    folder, name, base = _folder(root, site), repository(root), _base(site)
    ours, found = _flows(root, folder)
    lost = [] if name else ["not checked: PG-06, because .git/config names no repository on GitHub"]
    found += list(_sub_folder(root, site, name, base)) if name else []
    if _missing(site):
        found.append(Finding("PG-07", Place(folder, 1), "the site has no 404 page"))
    shown = f"base {base.value} in {rel(root, base.path)}" if base else "base not found"
    lines = [
        *(f"workflow: {rel(root, path)}" for path in ours),
        *([] if ours else [f"workflow: none found for the folder {folder}"]),
        f"repository: {name}, from .git/config" if name else "repository: none found",
        f"site: {folder}, {shown}",
        *(finding.text() for finding in sorted(set(found), key=lambda finding: finding.order)),
        *lost,
    ]
    total = f"{plural(len(ours), 'workflow')}, {plural(len(found), 'finding')}, {plural(len(lost), 'check')} not run"
    return [*lines, f"pages: {total}"], not found and not lost
