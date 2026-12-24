from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from devkit_storybook.audit import projects
from devkit_storybook.components import components, coverage
from devkit_storybook.files import BadInput, folder, plural
from devkit_storybook.imports import STATEMENT, Resolver
from devkit_storybook.jstext import Source
from devkit_storybook.project import Project
from devkit_storybook.props import Prop, Unit, units
from devkit_storybook.storyargs import Story, StoryFile, can_set_args, read
from devkit_storybook.typefiles import TypeFiles

DEFAULT_IMPORT = re.compile(r"\s*(\w+)")
RENAMED = re.compile(r"(\w+)\s+as\s+(\w+)")
NONE = "none"
NOT_PROVEN = "not proven"
COVERED = "covered"

Key = tuple[Path, str]


@dataclass(frozen=True)
class Shown:
    label: str
    story: Story


def _original(src: Source, local: str) -> str:
    for found in STATEMENT.finditer(src.code):
        clause = found.group(1)
        first = DEFAULT_IMPORT.match(clause)
        if first and first.group(1) == local:
            return "default"
        renamed = {new: old for old, new in RENAMED.findall(clause)}
        if local in renamed:
            return str(renamed[local])
    return local


def _candidates(resolver: Resolver, path: Path, found: StoryFile) -> set[Path]:
    if found.component is None:
        return set()
    name = _original(resolver.sources[path], found.component)
    return resolver.reached(path, frozenset({found.component if name == "default" else name}))


def _target(src: Source, found: StoryFile, files: list[Path], known: dict[Path, list[Unit]]) -> Key | None:
    if found.component is None or len(files) != 1:
        return None
    name = _original(src, found.component)
    named = [unit for unit in known[files[0]] if (unit.default and name == "default") or unit.name == name]
    return (files[0], named[0].name) if len(named) == 1 else None


def _hits(prop: Prop, value: str, stories: list[Shown], defaults: bool) -> list[str]:
    out = []
    for shown in stories:
        args = shown.story.args
        given = args.values.get(prop.name) if prop.name in args.values else None
        absent = prop.name not in args.values and not args.open and defaults and value == prop.absent
        if not shown.story.skip and (absent or (given is not None and given in (value, value.split(" or ")[0]))):
            out.append(shown.label)
    return out


def _unread(unit: Unit, shown: Shown) -> str:
    if shown.story.skip:
        return shown.story.skip
    args = shown.story.args
    unknown = [p.name for p in unit.props if p.name in args.values and args.values[p.name] is None]
    unset = [p.name for p in unit.props if args.open and p.name not in args.values]
    return "args" if unknown or unset else ""


def _props(unit: Unit, stories: list[Shown], defaults: bool, unread: bool) -> Iterator[tuple[str, str]]:
    for prop in unit.props:
        for value in prop.values:
            hits = _hits(prop, value, stories, defaults)
            blocked = not defaults and value == prop.absent and bool(stories)
            state = COVERED if hits else NOT_PROVEN if unread or blocked else NONE
            mark = " (default)" if value == prop.absent and "unset" not in value else ""
            yield f"  {prop.name}={value}{mark}: {', '.join(hits) or state}", state


def _notes(unit: Unit) -> Iterator[str]:
    if not unit.read:
        yield "  props not read"
    elif not (unit.props or unit.open or unit.unread or unit.more):
        yield "  no props"
    if unit.open:
        yield f"  open: {', '.join(unit.open)}"
    if unit.unread:
        yield f"  type not read: {', '.join(unit.unread)}"
    if unit.more:
        yield f"  other props not read: {unit.more}"


def report(project: Project) -> Iterator[tuple[str, str]]:
    resolver = Resolver(project)
    types = TypeFiles(project.sources, resolver.resolve)
    known = {path: units(path, src, types) for path, src in components(project).items()}
    files = {path: read(src, path, types) for path, src in project.stories.items()}
    reached = {path: [p for p in _candidates(resolver, path, found) if p in known] for path, found in files.items()}
    targets = {path: _target(project.stories[path], found, reached[path], known) for path, found in files.items()}
    importers = coverage(project)
    defaults = not any(can_set_args(src) for src in project.previews)
    for path, unit in ((path, unit) for path, found in known.items() for unit in found):
        own = [file for file in files if targets[file] == (path, unit.name)]
        stories = [
            Shown(f"{project.rel(file)}:{story.name}" if len(own) > 1 else story.name, story)
            for file in own
            for story in files[file].stories
        ]
        skipped = [f"{shown.label} ({why})" for shown in stories if (why := _unread(unit, shown))]
        others = [src.rel for src in importers[path] if src.rel not in {project.rel(file) for file in own}]
        closed_files = [
            file
            for file, found in files.items()
            if targets[file] is None
            and project.rel(file) in others
            and (found.component is None or path in reached[file])
        ]
        yield f"component: {project.rel(path)} {unit.name}", ""
        yield f"  stories: {', '.join(shown.label for shown in stories) or NONE}", ""
        yield from _props(unit, stories, defaults, bool(skipped or closed_files))
        yield from ((line, "") for line in _notes(unit))
        if skipped:
            yield f"  story not read: {', '.join(skipped)}", ""
        if not defaults and stories and any(prop.absent for prop in unit.props):
            yield "  default not proven: the preview can set args", ""
        if others and not own:
            yield f"  imported in: {', '.join(others)}", ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="List each component with its closed prop values and the stories that set each value."
    )
    parser.add_argument("path", type=Path, nargs="?", default=Path.cwd(), help="same as --root")
    parser.add_argument("--root", type=Path)
    args = parser.parse_args(argv)
    try:
        found = projects(folder(args.root or args.path))
    except BadInput as exc:
        print(f"states: {exc}", file=sys.stderr)
        return 2
    if not found:
        print("states: 0 storybooks")
        return 1
    rows = [row for project in found for row in report(project)]
    for line, _ in rows:
        print(line)
    count = Counter(state for _, state in rows)
    total = sum(line.startswith("component: ") for line, _ in rows)
    values = count[COVERED] + count[NOT_PROVEN] + count[NONE]
    print(
        f"states: {plural(total, 'component')}, {plural(values, 'value')}: "
        f"{count[COVERED]} with a story, {count[NOT_PROVEN]} not proven, {count[NONE]} with none"
    )
    return 1 if count[NOT_PROVEN] or count[NONE] else 0


if __name__ == "__main__":
    sys.exit(main())
