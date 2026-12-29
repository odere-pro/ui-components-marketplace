from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ui_astro.app import File, load, pages, shown, theme_imports
from ui_astro.catalog import Catalog, catalog
from ui_astro.files import BadInput, folder, plural, rel
from ui_astro.markup import CODE
from ui_astro.packages import ASTRO, FRAMEWORK, SCOPE, copies, find, mismatches
from ui_astro.served import SETS_MODE, SETS_SIDES, served

SWITCH = "ModeSwitch"
SIDES = "sideControls"
WIDTHS = "the columns change their width after each load"


def _packages(root: Path, found: Catalog | None) -> tuple[list[str], list[str]]:
    every = copies(root)
    names = [
        f"{name.removeprefix(SCOPE)} {', '.join(sorted({package.version for package in packages}))}"
        for name, packages in every.items()
    ]
    framework = find(FRAMEWORK, root)
    wrong = mismatches(root, every)
    rows = [
        f"packages: {', '.join(names) or 'none installed'}",
        f"framework: {f'astro {framework.version}' if framework else 'astro is not installed'}",
        f"mismatch: {'; '.join(wrong) or 'none'}",
        f"facts: {rel(root, found.folder / 'index.md') if found else 'none'}",
    ]
    findings = list(wrong)
    if ASTRO not in every:
        findings.append(f"{ASTRO} is not installed: install it, and guess no prop")
    elif found is None:
        findings.append(f"{ASTRO} {every[ASTRO][0].version} has no facts: update it, and guess no prop")
    elif found.version != every[ASTRO][0].version:
        findings.append(f"the facts are of version {found.version}, and {every[ASTRO][0].version} is installed")
    return rows, findings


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
    documents = {file.path for file in pages(files) if file.html}
    own = {place.path for place in places}
    if len(places) > 1 and not (own <= documents and len(own) == len(places)):
        return rows, [f"the theme is imported {len(places)} times: keep 1 import, in the layout"]
    return rows, []


def _document(file: File, switch: bool, elsewhere: bool) -> tuple[str, list[str]]:
    html = file.html
    if html is None:
        return "", []
    lang, mode = html.get("lang"), html.get("data-mode")
    place = file.place(html.offset).text()
    row = f"page: {place} lang {shown(html, lang)}, data-mode {shown(html, mode)}, "
    row += f"pre-paint script {'yes' if file.pre_paint else 'no'}"
    findings = []
    if not html.spread and (lang is None or (lang.kind != "code" and not lang.value.strip())):
        findings.append(f"{place} has no lang on the html element")
    if switch and mode is not None and mode.kind != CODE:
        findings.append(f"{place} has a fixed data-mode and the app has a {SWITCH}: remove the data-mode")
    if switch and mode is None and not file.pre_paint and not elsewhere:
        findings.append(f"{place} has no pre-paint script and the app has a {SWITCH}: the wrong mode can flash")
    return row, findings


def _documents(files: list[File], extra: str) -> tuple[list[str], list[str]]:
    rows, findings = [], []
    astro = pages(files)
    switch = any(name == SWITCH for file in astro for _, name in file.used())
    own = any(file.pre_paint and not file.html for file in astro) or any(file.sends_mode for file in files)
    elsewhere = own or SETS_MODE.search(extra) is not None
    for file in astro:
        row, found = _document(file, switch, elsewhere)
        rows += [row] if row else []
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
