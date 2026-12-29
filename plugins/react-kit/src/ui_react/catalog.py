from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from ui_react.files import read
from ui_react.packages import facts_folder

VERSION = re.compile(r"facts of version (\S+?)\.?(?:\s|$)")
INDEX_ROW = re.compile(r"^\| (\w+) \|.*\| `(\w+)\.md` \|\s*$", re.M)
BRINGS_THEME = re.compile(r"[^.\n]*import it for you")
NAME = re.compile(r"\b[A-Z]\w+")
CELLS = re.compile(r"(?<!\\)\|")
CHOICE = re.compile(r"'([^']*)'")
CHOICES = re.compile(r"'[^']*'(?: \| '[^']*')*")
WRITES_H1 = re.compile(r"^- `title` is the (?:only )?`h1`", re.M)
REQUIRED = "required"
REMOVED = "Removed"
ROW = re.compile(r"^\| `\w+` \| `(on\w+)` \|", re.M)
LISTENER = re.compile(r"on[A-Z]")
ITEM = re.compile(r"^- `(\w+)`", re.M)
DEFAULT = "default"
PLACE = re.compile(r"\{(\w+)\}")


@dataclass(frozen=True)
class Prop:
    name: str
    type: str
    default: str

    @property
    def required(self) -> bool:
        return self.default == REQUIRED

    @property
    def choices(self) -> tuple[str, ...]:
        return tuple(CHOICE.findall(self.type)) if CHOICES.fullmatch(self.type) else ()


@dataclass(frozen=True)
class Component:
    name: str
    props: dict[str, Prop]
    removed: dict[str, str]
    writes_h1: bool
    slots: frozenset[str] = frozenset()
    events: frozenset[str] = frozenset()
    places: frozenset[str] = frozenset()

    @property
    def listeners(self) -> frozenset[str]:
        return self.events | {name for name in self.props if LISTENER.match(name)}

    @property
    def held(self) -> frozenset[str]:
        return frozenset(name for name in self.props if f"{DEFAULT}{name[0].upper()}{name[1:]}" in self.props)

    @property
    def content(self) -> frozenset[str]:
        return self.slots | self.props.keys()

    @property
    def listed(self) -> frozenset[str]:
        return self.content | self.removed.keys()

    @property
    def level(self) -> int | None:
        prop = self.props.get("level")
        return int(prop.default) if prop and prop.default.isdigit() else None


def _section(text: str, heading: str) -> str:
    _, found, rest = text.partition(f"\n## {heading}\n")
    return rest.split("\n## ", 1)[0] if found else ""


def _cell(text: str) -> str:
    return text.strip().replace("\\|", "|").strip("`").strip()


def component(name: str, text: str) -> Component:
    props, removed = {}, {}
    for line in _section(text, "Props").splitlines():
        parts = [part.strip() for part in CELLS.split(line)[1:-1]]
        cells = [_cell(part) for part in parts]
        if len(cells) < 3 or not re.fullmatch(r"[a-z]\w*", cells[0]):
            continue
        if parts[1] == REMOVED:
            removed[cells[0]] = parts[-1].replace("\\|", "|")
        else:
            props[cells[0]] = Prop(cells[0], cells[1], cells[2])
    slots = frozenset(ITEM.findall(_section(text, "Slots")))
    events = frozenset(ROW.findall(_section(text, "Events")))
    places = frozenset(PLACE.findall(text.split("\n## Example", 1)[0]))
    return Component(name, props, removed, WRITES_H1.search(text) is not None, slots, events, places)


@dataclass(frozen=True)
class Catalog:
    folder: Path
    index: str
    _read: dict[str, Component] = field(default_factory=dict)

    @cached_property
    def names(self) -> frozenset[str]:
        return frozenset(row[0] for row in INDEX_ROW.findall(self.index) if row[0] == row[1])

    @property
    def version(self) -> str:
        found = VERSION.search(self.index)
        return found.group(1) if found else "unknown"

    @property
    def brings_theme(self) -> frozenset[str]:
        found = BRINGS_THEME.search(self.index)
        return frozenset(NAME.findall(found.group())) & self.names if found else frozenset()

    @cached_property
    def classes(self) -> re.Pattern[str]:
        names = (re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "-", name).lower() for name in sorted(self.names, reverse=True))
        return re.compile(rf"(?<![\w-])ui-(?:{'|'.join(names)})(?!\w|-\w)")

    @cached_property
    def props(self) -> frozenset[str]:
        return frozenset(prop for name in self.names if (item := self.get(name)) for prop in item.props)

    def get(self, name: str) -> Component | None:
        if name not in self.names or not (self.folder / f"{name}.md").is_file():
            return None
        if name not in self._read:
            self._read[name] = component(name, read(self.folder / f"{name}.md"))
        return self._read[name]


def catalog(root: Path) -> Catalog | None:
    folder = facts_folder(root)
    return Catalog(folder, read(folder / "index.md")) if folder else None
