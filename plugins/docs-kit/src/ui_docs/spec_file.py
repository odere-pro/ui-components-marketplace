from __future__ import annotations

import re
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ui_docs.files import BadInput, read

NAME = "live-docs.toml"
KINDS = ("landing", "idea", "how-it-works", "architecture", "docs", "faq")
NEEDED = KINDS[:5]
TITLES = {"docs": "Documentation", "faq": "FAQ"}
FRAMEWORKS = ("astro", "svelte", "react")
WAYS = ("command-line", "api", "mcp")
NONE = "none"
TOP = {"framework": str, "name": str, "lead": str, "link": list, "part": list, "covers": dict}
PART = {"kind": str, "title": str, "card": list, "section": list}
SECTION = {"title": str, "id": str, "block": str, "source": str, "accept": list}
CARD = {"title": str, "text": str, "target": str}
LINK = {"label": str, "href": str}
HEAD = re.compile(r"^[ \t]*\[\[[ \t]*([a-z.]+)[ \t]*\]\]", re.M)


@dataclass(frozen=True)
class Section:
    title: str
    id: str
    block: str
    source: str
    accept: tuple[str, ...]
    line: int


@dataclass(frozen=True)
class Card:
    title: str
    target: str
    line: int


@dataclass(frozen=True)
class Part:
    kind: str
    title: str
    line: int
    sections: tuple[Section, ...] = ()
    cards: tuple[Card, ...] = ()


@dataclass(frozen=True)
class Link:
    label: str
    href: str
    line: int


@dataclass(frozen=True)
class Spec:
    path: Path
    framework: str
    name: str
    lead: str
    parts: tuple[Part, ...]
    links: tuple[Link, ...]
    covers: dict[str, str]
    faults: tuple[tuple[int, str], ...] = field(default=())

    @property
    def numbered(self) -> tuple[Part, ...]:
        return tuple(part for part in self.parts if part.kind != "landing")

    @property
    def sections(self) -> tuple[Section, ...]:
        return tuple(section for part in self.parts for section in part.sections)


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


class _Reader:
    def __init__(self, text: str) -> None:
        self.faults: list[tuple[int, str]] = []
        self.lines: dict[str, list[int]] = {}
        for hit in HEAD.finditer(text):
            self.lines.setdefault(hit[1], []).append(text.count("\n", 0, hit.start()) + 1)

    def line(self, table: str) -> int:
        found = self.lines.get(table, [])
        return found.pop(0) if found else 1

    def table(self, data: object, keys: Mapping[str, type], where: str, line: int) -> dict[str, Any]:
        if not isinstance(data, dict):
            self.faults.append((line, f"{where} is not a table"))
            return {}
        for key, value in data.items():
            if key not in keys:
                self.faults.append((line, f'{where} has the key "{key}", which the spec does not have'))
            elif not isinstance(value, keys[key]):
                self.faults.append((line, f'the key "{key}" of {where} is not a {keys[key].__name__}'))
        return {key: value for key, value in data.items() if isinstance(value, keys.get(key, ()))}

    def tables(self, data: object) -> list[object]:
        return list(data) if isinstance(data, list) else []

    def section(self, data: object) -> Section:
        line = self.line("part.section")
        found = self.table(data, SECTION, "a section", line)
        title = str(found.get("title", ""))
        accept = tuple(str(item) for item in found.get("accept", []))
        block, source = str(found.get("block", "")), str(found.get("source", ""))
        return Section(title, str(found.get("id", "")) or slug(title), block, source, accept, line)

    def card(self, data: object) -> Card:
        line = self.line("part.card")
        found = self.table(data, CARD, "a card", line)
        return Card(str(found.get("title", "")), str(found.get("target", "")), line)

    def part(self, data: object) -> Part:
        line = self.line("part")
        found = self.table(data, PART, "a part", line)
        cards = tuple(self.card(item) for item in self.tables(found.get("card")))
        sections = tuple(self.section(item) for item in self.tables(found.get("section")))
        return Part(str(found.get("kind", "")), str(found.get("title", "")), line, sections, cards)

    def link(self, data: object) -> Link:
        line = self.line("link")
        found = self.table(data, LINK, "a link", line)
        return Link(str(found.get("label", "")), str(found.get("href", "")), line)


def load(path: Path) -> Spec:
    if not path.is_file():
        raise BadInput(f"{path} is not a file")
    text = read(path)
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise BadInput(f"{path} is not TOML: {exc}") from None
    reader = _Reader(text)
    top = reader.table(data, TOP, "the spec", 1)
    links = tuple(reader.link(item) for item in reader.tables(top.get("link")))
    parts = tuple(reader.part(item) for item in reader.tables(top.get("part")))
    covers = {str(key): str(value) for key, value in top.get("covers", {}).items()}
    for key in ("framework", "name", "lead"):
        if not str(top.get(key, "")).strip():
            reader.faults.append((1, f'the spec has no "{key}"'))
    return Spec(
        path,
        str(top.get("framework", "")),
        str(top.get("name", "")),
        str(top.get("lead", "")),
        parts,
        links,
        covers,
        tuple(reader.faults),
    )
