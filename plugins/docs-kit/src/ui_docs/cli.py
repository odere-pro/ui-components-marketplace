from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

from ui_docs import blocks, pages, shape_css, shape_rules, spec, spec_file
from ui_docs.files import BadInput, folder, plural
from ui_docs.links import RULES as SITE_RULES
from ui_docs.project import NotChecked, commit, results
from ui_docs.rule import Finding
from ui_docs.rules import RULES as PAGE_RULES
from ui_docs.rules import styles
from ui_docs.site import Site, load
from ui_docs.sources import sources

Check = Callable[[Site, Path], Iterator[Finding]]


def _pages(site: Site) -> list[Finding]:
    found = list(styles(site))
    for page in site.pages:
        found += [finding for rule in PAGE_RULES for finding in rule(page)]
        found += [finding for rule in SITE_RULES for finding in rule(site, page)]
    return found


SHAPE = "SH-01 to SH-14"
SIZE = "LD-34"
HEAVY = ("svelte", "react")


def _shape(site: Site, path: Path | None) -> tuple[list[Finding], str, str]:
    if path is None:
        return [], f"not checked: {SHAPE}, because --spec is not given", ""
    plan = spec_file.load(path)
    if spec.broken(plan):
        return [], f"not checked: {SHAPE}, because the spec has a finding: run the command spec", plan.framework
    return [*shape_rules.check(site, plan), *shape_css.check(path.parent)], "", plan.framework


def _facts(site: Site, args: argparse.Namespace) -> tuple[list[Finding], list[str], bool]:
    found: list[Finding] = []
    lost, failed = [], False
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
    return found, lost, failed


def _note(finding: Finding) -> str:
    size = finding.message.partition(", and the limit is ")
    return f"note: {finding.place.text()} {size[0]}. The limit of {size[2]} is for Astro"


def _check(args: argparse.Namespace) -> int:
    site = load(folder(args.site), args.base)
    shape, skipped, framework = _shape(site, args.spec)
    facts, lost, failed = _facts(site, args)
    found = sorted({*_pages(site), *shape, *facts}, key=lambda finding: finding.order)
    notes = [_note(finding) for finding in found if finding.rule == SIZE and framework in HEAVY]
    lines = [finding.text() for finding in found if finding.rule != SIZE or framework not in HEAVY]
    if skipped:
        lost.append(skipped)
        failed = failed or args.spec is not None
    total = f"{plural(len(site.pages), 'page')}, {plural(len(lines), 'finding')}, {plural(len(lost), 'check')} not run"
    print("\n".join([*lines, *notes, *lost, f"docs check: {total}"]))
    return 1 if lines or failed else 0


def _sources(args: argparse.Namespace) -> int:
    lines, right = sources(folder(args.root))
    print("\n".join(lines))
    return 0 if right else 1


def _spec(args: argparse.Namespace) -> int:
    root = folder(args.root) if args.root else folder(args.file.parent)
    lines, right = spec.report(args.file, root)
    print("\n".join(lines))
    return 0 if right else 1


def _blocks(args: argparse.Namespace) -> int:
    lines, right = blocks.report(folder(args.root))
    print("\n".join(lines))
    return 0 if right else 1


def _publish(args: argparse.Namespace) -> int:
    lines, right = pages.report(folder(args.root), folder(args.site) if args.site else None)
    print("\n".join(lines))
    return 0 if right else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python3 -m ui_docs",
        description="Find the facts for a live docs site, or check a built one. Reads files only.",
    )
    commands = parser.add_subparsers(required=True)
    find = commands.add_parser("sources", help="list each source of facts of a project with its count")
    find.add_argument("--root", type=Path, default=Path.cwd(), help="the folder of the project")
    find.set_defaults(run=_sources)
    check = commands.add_parser("check", help="check the pages of a built site")
    check.add_argument("--site", type=Path, required=True, help="the folder of the built site")
    check.add_argument("--spec", type=Path, help="the file live-docs.toml, for the shape of the pages")
    check.add_argument("--data", type=Path, help="the folder with results.json")
    check.add_argument("--root", type=Path, help="the folder of the project, for its commit")
    check.add_argument("--base", default="/", help="the sub-folder of the host, such as /store-orders")
    check.set_defaults(run=_check)
    plan = commands.add_parser("spec", help="check the spec file of a site against the fixed thread")
    plan.add_argument("--file", type=Path, required=True, help="the file live-docs.toml")
    plan.add_argument("--root", type=Path, help="the folder of the project, for each source file")
    plan.set_defaults(run=_spec)
    parts = commands.add_parser(
        "blocks", help="list the blocks, and each component that the installed facts do not have"
    )
    parts.add_argument("--root", type=Path, default=Path.cwd(), help="the folder of the app")
    parts.set_defaults(run=_blocks)
    publish = commands.add_parser("pages", help="check that a project is ready for GitHub Pages")
    publish.add_argument("--root", type=Path, default=Path.cwd(), help="the folder of the project")
    publish.add_argument("--site", type=Path, help="the folder of the site, if it has no live-docs.toml")
    publish.set_defaults(run=_publish)
    args = parser.parse_args(argv)
    try:
        return int(args.run(args))
    except BadInput as exc:
        print(f"docs: {exc}", file=sys.stderr)
        return 2
