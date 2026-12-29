from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

from ui_astro.docs_facts import NotChecked, commit, results
from ui_astro.docs_links import RULES as SITE_RULES
from ui_astro.docs_rules import RULES as PAGE_RULES
from ui_astro.docs_rules import styles
from ui_astro.docs_site import Site, load
from ui_astro.docs_sources import sources
from ui_astro.files import BadInput, folder, plural
from ui_astro.rule import Finding

Check = Callable[[Site, Path], Iterator[Finding]]


def _pages(site: Site) -> list[Finding]:
    found = list(styles(site))
    for page in site.pages:
        found += [finding for rule in PAGE_RULES for finding in rule(page)]
        found += [finding for rule in SITE_RULES for finding in rule(site, page)]
    return found


def _check(args: argparse.Namespace) -> int:
    site = load(folder(args.site), args.base)
    found, lost, failed = _pages(site), [], False
    checks: tuple[tuple[str, str, Path | None, Check], ...] = (
        ("LD-28", "--data", args.data, results),
        ("LD-30", "--root", args.root, commit),
    )
    for code, option, path, check in checks:
        if path is None:
            lost.append(f"not checked: {code}, because {option} is not given")
            continue
        try:
            found += check(site, folder(path))
        except NotChecked as exc:
            lost.append(f"not checked: {code}, because {exc}")
            failed = True
    lines = [finding.text() for finding in sorted(set(found), key=lambda finding: finding.order)]
    total = f"{plural(len(site.pages), 'page')}, {plural(len(lines), 'finding')}, {plural(len(lost), 'check')} not run"
    print("\n".join([*lines, *lost, f"docs check: {total}"]))
    return 1 if lines or failed else 0


def _sources(args: argparse.Namespace) -> int:
    lines, right = sources(folder(args.root))
    print("\n".join(lines))
    return 0 if right else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Find the facts for a docs site, or check a built one. Reads files only."
    )
    commands = parser.add_subparsers(required=True)
    find = commands.add_parser("sources", help="list each source of facts of a project with its count")
    find.add_argument("--root", type=Path, default=Path.cwd(), help="the folder of the project")
    find.set_defaults(run=_sources)
    check = commands.add_parser("check", help="check the pages of a built site")
    check.add_argument("--site", type=Path, required=True, help="the folder of the built site")
    check.add_argument("--data", type=Path, help="the folder with results.json")
    check.add_argument("--root", type=Path, help="the folder of the project, for its commit")
    check.add_argument("--base", default="/", help="the sub-folder of the host, such as /store-orders")
    check.set_defaults(run=_check)
    args = parser.parse_args(argv)
    try:
        return int(args.run(args))
    except BadInput as exc:
        print(f"docs: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
