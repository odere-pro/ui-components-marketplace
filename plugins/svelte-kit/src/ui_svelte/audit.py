from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable
from pathlib import Path

from ui_svelte.app import STYLES, SVELTE_FILE, File, load
from ui_svelte.catalog import Catalog, catalog
from ui_svelte.files import BadInput, folder, plural, rel
from ui_svelte.packages import SVELTE
from ui_svelte.rule import Finding
from ui_svelte.rules_app import SOURCES, lost_filters
from ui_svelte.rules_markup import RULES as MARKUP_RULES
from ui_svelte.rules_package import undeclared
from ui_svelte.rules_page import second_marks
from ui_svelte.rules_style import RULES as STYLE_RULES
from ui_svelte.rules_svelte import RULES as SVELTE_RULES


def audit(root: Path, files: Iterable[File], facts: Catalog) -> list[Finding]:
    found = set()
    for file in files:
        found |= set(undeclared(root, file))
        rules = (*MARKUP_RULES, *SVELTE_RULES, *STYLE_RULES) if file.path.endswith(SVELTE_FILE) else STYLE_RULES
        for rule in rules:
            found |= set(rule(file, facts))
    return sorted(found, key=lambda finding: finding.order)


def unread(files: Iterable[File]) -> list[str]:
    return [
        f"not read: {file.place(tag.offset).text()} has a style with lang {lang.value}"
        for file in files
        if file.path.endswith(SVELTE_FILE)
        for tag in file.page.blocks("style")
        if (lang := tag.get("lang"))
    ]


def _chosen(root: Path, wanted: list[Path]) -> list[File]:
    files = load(root, (SVELTE_FILE, *STYLES))
    if not wanted:
        return files
    known = {file.path: file for file in files}
    names = [rel(root, (path if path.is_absolute() else root / path)) for path in wanted]
    lost = [name for name in names if name not in known]
    if lost:
        raise BadInput(f"{lost[0]} is not a .svelte or .css file of the app")
    return [known[name] for name in dict.fromkeys(names)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check the .svelte and .css files of an app that uses the @odere-pro components. Reads files only."
    )
    parser.add_argument("path", type=Path, nargs="?", default=Path.cwd(), help="same as --root")
    parser.add_argument("--root", type=Path, help="the folder of the app")
    parser.add_argument("--file", type=Path, action="append", default=[], help="check this file only; repeat it")
    args = parser.parse_args(argv)
    try:
        root = folder(args.root or args.path)
        facts, files = catalog(root), _chosen(root, args.file)
        if facts is None:
            print(f"audit: {SVELTE} has no facts for this app, so nothing is checked")
            return 1
        app = load(root, SOURCES)
        whole = [*lost_filters(files, app, facts), *second_marks(files, app, facts)]
        findings = sorted({*audit(root, files, facts), *whole}, key=lambda finding: finding.order)
        skipped = unread(files)
    except BadInput as exc:
        print(f"audit: {exc}", file=sys.stderr)
        return 2
    print(f"checked with the facts of {SVELTE} {facts.version}")
    for line in [*(finding.text() for finding in findings), *skipped]:
        print(line)
    print(f"audit: {plural(len(files), 'file')}, {plural(len(findings), 'finding')}, {len(skipped)} not read")
    return 1 if findings or skipped else 0


if __name__ == "__main__":
    sys.exit(main())
