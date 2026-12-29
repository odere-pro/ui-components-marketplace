from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from ui_react.app import File, load, pages, shown, theme_imports
from ui_react.catalog import Catalog, catalog
from ui_react.files import BadInput, Place, folder, plural, rel
from ui_react.markup import CODE, Tag
from ui_react.packages import FRAMEWORK, REACT, SCOPE, copies, find, mismatches
from ui_react.served import SETS_MODE, SETS_SIDES, served

SWITCH = "ModeSwitch"
SIDES = "sideControls"
WIDTHS = "the columns change their width after each load"
DRAWS = "react-dom"
QUIET = "suppressHydrationWarning"
FILLED_IN = re.compile(r"%[\w.-]+%")


def _framework(root: Path) -> tuple[str, list[str]]:
    found = [package for name in (FRAMEWORK, DRAWS) if (package := find(name, root))]
    row = f"framework: {', '.join(f'{item.name} {item.version}' for item in found) or 'react is not installed'}"
    if len({item.version for item in found}) > 1:
        return row, [f"{found[0].name} {found[0].version} and {found[1].name} {found[1].version} must be equal"]
    return row, []


def _packages(root: Path, found: Catalog | None) -> tuple[list[str], list[str]]:
    every = copies(root)
    names = [
        f"{name.removeprefix(SCOPE)} {', '.join(sorted({package.version for package in packages}))}"
        for name, packages in every.items()
    ]
    framework, unequal = _framework(root)
    wrong = [*mismatches(root, every), *unequal]
    rows = [
        f"packages: {', '.join(names) or 'none installed'}",
        framework,
        f"mismatch: {'; '.join(wrong) or 'none'}",
        f"facts: {rel(root, found.folder / 'index.md') if found else 'none'}",
    ]
    findings = list(wrong)
    if REACT not in every:
        findings.append(f"{REACT} is not installed: install it, and guess no prop")
    elif found is None:
        findings.append(f"{REACT} {every[REACT][0].version} has no facts: update it, and guess no prop")
    elif found.version != every[REACT][0].version:
        findings.append(f"the facts are of version {found.version}, and {every[REACT][0].version} is installed")
    return rows, findings


def _apart(places: list[Place], files: list[File]) -> bool:
    paths = {place.path for place in places}
    return len(paths) == len(places) and paths <= {entry for file in files for entry in file.entries}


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
    if len(places) > 1 and not _apart(places, files):
        return rows, [f"the theme is imported {len(places)} times: keep 1 import, in the file that starts the app"]
    return rows, []


def _mode(place: str, html: Tag, *, server: bool, pre_paint: bool, in_react: bool) -> list[str]:
    mode = html.get("data-mode")
    if mode is not None and mode.kind != CODE and not FILLED_IN.fullmatch(mode.value):
        return [f"{place} has a fixed data-mode and the app has a {SWITCH}: remove the data-mode"]
    findings = []
    if mode is None and server and not pre_paint:
        findings.append(f"{place} has no pre-paint script and the app has a {SWITCH}: the wrong mode can flash")
    if in_react and html.get(QUIET) is None and not html.spread:
        findings.append(f"{place} has no {QUIET}, and the pre-paint script changes the html element before React")
    return findings


def _documents(files: list[File], extra: str) -> tuple[list[str], list[str]]:
    rows, findings = [], []
    switch = any(name == SWITCH for file in pages(files) for _, name in file.used())
    server = any(file.server for file in files)
    shared = SETS_MODE.search(extra) is not None or any(
        file.pre_paint for file in files if not file.path.endswith("index.html")
    )
    for file in files:
        html = file.html
        if html is None:
            continue
        lang, place = html.get("lang"), file.place(html.offset).text()
        pre_paint = shared or file.pre_paint
        row = f"page: {place} lang {shown(html, lang)}, data-mode {shown(html, html.get('data-mode'))}, "
        rows.append(f"{row}pre-paint script {'yes' if pre_paint else 'no'}, server render {'yes' if server else 'no'}")
        if (lang is None and not html.spread) or (lang is not None and not lang.value.strip()):
            findings.append(f"{place} has no lang on the html element")
        if switch:
            in_react = file in pages(files)
            findings += _mode(place, html, server=server, pre_paint=pre_paint, in_react=in_react)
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
    return rows, findings + (_side_columns(files, found, extra) if any(file.server for file in files) else [])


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
