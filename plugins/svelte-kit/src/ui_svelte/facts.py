from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from ui_svelte.app import File, load, pages, shown, theme_imports
from ui_svelte.catalog import Catalog, catalog
from ui_svelte.files import BadInput, folder, plural, rel
from ui_svelte.markup import Tag
from ui_svelte.packages import FRAMEWORK, SCOPE, SVELTE, copies, find, mismatches
from ui_svelte.served import SETS_MODE, SETS_SIDES, served

SWITCH = "ModeSwitch"
SIDES = "sideControls"
WIDTHS = "the columns change their width after each load"
FRAMEWORKS = {"svelte": FRAMEWORK, "kit": "@sveltejs/kit"}
LAYOUT = "+layout"
FILLED_IN = re.compile(r"%[\w.-]+%")


def _packages(root: Path, found: Catalog | None) -> tuple[list[str], list[str]]:
    every = copies(root)
    names = [
        f"{name.removeprefix(SCOPE)} {', '.join(sorted({package.version for package in packages}))}"
        for name, packages in every.items()
    ]
    installed = [f"{label} {package.version}" for label, name in FRAMEWORKS.items() if (package := find(name, root))]
    wrong = mismatches(root, every)
    rows = [
        f"packages: {', '.join(names) or 'none installed'}",
        f"framework: {', '.join(installed) or 'svelte is not installed'}",
        f"mismatch: {'; '.join(wrong) or 'none'}",
        f"facts: {rel(root, found.folder / 'index.md') if found else 'none'}",
    ]
    findings = list(wrong)
    if SVELTE not in every:
        findings.append(f"{SVELTE} is not installed: install it, and guess no prop")
    elif found is None:
        findings.append(f"{SVELTE} {every[SVELTE][0].version} has no facts: update it, and guess no prop")
    elif found.version != every[SVELTE][0].version:
        findings.append(f"the facts are of version {found.version}, and {every[SVELTE][0].version} is installed")
    return rows, findings


def _apart(paths: list[str]) -> bool:
    layouts = [Path(path).parent for path in paths if Path(path).name.startswith(LAYOUT)]
    inside = any(one in (other, *other.parents) for at, one in enumerate(layouts) for other in layouts[at + 1 :])
    around = any(other in one.parents for at, one in enumerate(layouts) for other in layouts[at + 1 :])
    return len(layouts) == len(paths) and not inside and not around


def _theme(files: list[File], found: Catalog | None) -> tuple[list[str], list[str]]:
    places = theme_imports(files)
    brings = found.brings_theme if found else frozenset()
    brought = [
        f"{name} in {file.place(tag.offset).text()}"
        for file in pages(files)
        for tag, name in file.used()
        if name in brings
    ]
    listed = ", ".join(place.text() for place in places)
    rows = [f"theme: {plural(len(places), 'import')}{f' ({listed})' if places else ''}"]
    rows.append(f"theme from a layout component: {', '.join(brought) or 'none'}")
    if not places and not brought and any(file.used() for file in pages(files)):
        return rows, ["no file imports the theme, so the components have no style"]
    if len(places) > 1 and not _apart([place.path for place in places]):
        return rows, [f"the theme is imported {len(places)} times: keep 1 import, in the root layout"]
    return rows, []


def _document(file: File, html: Tag, switch: bool, pre_paint: bool) -> tuple[str, list[str]]:
    lang, mode = html.get("lang"), html.get("data-mode")
    place = file.place(html.offset).text()
    row = f"page: {place} lang {shown(html, lang)}, data-mode {shown(html, mode)}, "
    row += f"pre-paint script {'yes' if pre_paint else 'no'}"
    findings = []
    if lang is None or not lang.value.strip():
        findings.append(f"{place} has no lang on the html element")
    fixed = mode is not None and not FILLED_IN.fullmatch(mode.value)
    if switch and fixed:
        findings.append(f"{place} has a fixed data-mode and the app has a {SWITCH}: remove the data-mode")
    if switch and mode is None and not pre_paint:
        findings.append(f"{place} has no pre-paint script and the app has a {SWITCH}: the wrong mode can flash")
    return row, findings


def _documents(files: list[File], extra: str) -> tuple[list[str], list[str]]:
    rows, findings = [], []
    switch = any(name == SWITCH for file in pages(files) for _, name in file.used())
    shared = SETS_MODE.search(extra) is not None or any(file.pre_paint for file in files if file.html is None)
    for file in files:
        if file.html:
            row, found = _document(file, file.html, switch, shared or file.pre_paint)
            rows.append(row)
            findings += found
    return rows or ["page: no file has an html element"], findings


def _side_columns(files: list[File], found: Catalog | None, extra: str) -> list[str]:
    names = {name for file in pages(files) for _, name in file.used()}
    known = {name for name in names if found and (item := found.get(name)) and SIDES in item.props}
    places = [
        file.place(tag.offset).text()
        for file in pages(files)
        for tag, name in file.used()
        if name in known and tag.given(SIDES)
    ]
    if not places or SETS_SIDES.search(extra) or any(file.side_paint for file in files):
        return []
    return [f"{', '.join(places)} has {SIDES}, and no file has the script sideColumns.prePaint: {WIDTHS}"]


def report(root: Path) -> tuple[list[str], list[str]]:
    found, files, extra = catalog(root), load(root), served(root)
    rows, findings = [], []
    for part, faults in (_packages(root, found), _theme(files, found), _documents(files, extra)):
        rows += part
        findings += faults
    return rows, findings + _side_columns(files, found, extra)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Print the facts of an app that uses the @odere-pro components. Reads files only."
    )
    parser.add_argument("path", type=Path, nargs="?", default=Path.cwd(), help="same as --root")
    parser.add_argument("--root", type=Path, help="the folder of the app")
    args = parser.parse_args(argv)
    try:
        rows, findings = report(folder(args.root or args.path))
    except BadInput as exc:
        print(f"facts: {exc}", file=sys.stderr)
        return 2
    print("\n".join([*rows, *(f"finding: {item}" for item in findings)]))
    print(f"facts: {plural(len(findings), 'finding')}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
