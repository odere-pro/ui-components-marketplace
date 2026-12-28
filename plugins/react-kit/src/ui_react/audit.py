from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable
from pathlib import Path

from ui_react.app import PAGES, STYLES, File, load
from ui_react.catalog import Catalog, catalog
from ui_react.files import BadInput, folder, plural, rel, tree
from ui_react.packages import REACT
from ui_react.rule import Finding
from ui_react.rules_app import RULES as APP_RULES
from ui_react.rules_markup import RULES as MARKUP_RULES
from ui_react.rules_package import undeclared
from ui_react.rules_page import RULES as PAGE_RULES
from ui_react.rules_react import RULES as REACT_RULES
from ui_react.rules_style import RULES as STYLE_RULES

UNREAD = (".scss", ".sass", ".less", ".styl")


def audit(root: Path, files: Iterable[File], facts: Catalog) -> list[Finding]:
    found = set()
    for file in files:
        found |= set(undeclared(root, file))
        rules = (*MARKUP_RULES, *REACT_RULES, *STYLE_RULES) if file.path.endswith(PAGES) else STYLE_RULES
        for rule in rules:
            found |= set(rule(file, facts))
    return sorted(found, key=lambda finding: finding.order)


def _chosen(root: Path, app: list[File], wanted: list[Path]) -> list[File]:
    if not wanted:
        return app
    known = {file.path: file for file in app}
    names = [rel(root, (path if path.is_absolute() else root / path)) for path in wanted]
    lost = [name for name in names if name not in known]
    if lost:
        raise BadInput(f"{lost[0]} is not a .tsx, .jsx or .css file of the app")
    return [known[name] for name in dict.fromkeys(names)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check the .tsx, .jsx and .css files of an app that uses the @odere-pro components. Reads only."
    )
    parser.add_argument("path", type=Path, nargs="?", default=Path.cwd(), help="same as --root")
    parser.add_argument("--root", type=Path, help="the folder of the app")
    parser.add_argument("--file", type=Path, action="append", default=[], help="check this file only; repeat it")
    args = parser.parse_args(argv)
    try:
        root = folder(args.root or args.path)
        facts, app = catalog(root), load(root, (*PAGES, *STYLES))
        files = _chosen(root, app, args.file)
        if facts is None:
            print(f"audit: {REACT} has no facts for this app, so nothing is checked")
            return 1
        found = {
            *audit(root, files, facts),
            *(item for rule in (*APP_RULES, *PAGE_RULES) for item in rule(files, app, facts)),
        }
        skipped = [] if args.file else [f"not read: {rel(root, path)} is not CSS" for path in tree(root, UNREAD)]
    except BadInput as exc:
        print(f"audit: {exc}", file=sys.stderr)
        return 2
    print(f"checked with the facts of {REACT} {facts.version}")
    for line in [*(item.text() for item in sorted(found, key=lambda item: item.order)), *skipped]:
        print(line)
    print(f"audit: {plural(len(files), 'file')}, {plural(len(found), 'finding')}, {len(skipped)} not read")
    return 1 if found or skipped else 0


if __name__ == "__main__":
    sys.exit(main())
