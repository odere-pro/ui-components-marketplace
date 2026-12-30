from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ui_docs.files import rel

SCOPE = "@odere-pro/ui-components-kit-"
LIBRARIES = ("astro", "svelte", "react")
FACTS = Path("dist") / "facts"
PATTERN = Path("patterns") / "live-docs.md"


@dataclass(frozen=True)
class Block:
    name: str
    place: str
    need: str
    components: tuple[str, ...]
    example: str


BLOCKS = (
    Block(
        "shell",
        "page",
        "The frame of each page: 2 side columns, the name, the part list, the progress, the search, the mode, the foot",
        (
            "Frame",
            "Kicker",
            "PartNav",
            "Popover",
            "ProgressBar",
            "Toc",
            "PartMenu",
            "SearchDialog",
            "Button",
            "PageFoot",
            "Link",
        ),
        "Examples/Live docs",
    ),
    Block(
        "landing",
        "page",
        "The first screen: the name, 1 sentence and 2 to 4 start cards",
        ("PageTitle", "CardGrid", "Card", "Link"),
        "Examples/Live docs",
    ),
    Block(
        "text",
        "section",
        "Text with a list and a warning",
        ("Part", "Section", "Markdown", "Callout", "List"),
        "",
    ),
    Block(
        "steps-with-commands",
        "section",
        "Steps that the reader does in order, each with a command to copy",
        ("Section", "List", "InlineCommand", "CopyButton", "Callout"),
        "Compositions/Content/Examples/Steps with commands",
    ),
    Block(
        "result-tiles",
        "section",
        "2 to 6 main numbers, each with its goal and a verdict",
        ("StatTiles", "Badge"),
        "",
    ),
    Block(
        "diagram-with-a-key",
        "section",
        "A drawing, and a table that links each box to its section",
        ("Figure", "Table", "Link"),
        "Compositions/Content/Examples/Diagram with a key",
    ),
    Block(
        "budget-chart",
        "section",
        "Measured values against a target, with the same numbers in a table",
        ("BarChart", "Table"),
        "Compositions/Data/Examples/Budget chart",
    ),
    Block(
        "command-reference",
        "section",
        "Each command of the project in a table with a filter, and a copy control in the first cell",
        ("FilterBar", "Table", "InlineCommand"),
        "Compositions/Data/Examples/Command reference",
    ),
    Block(
        "api-reference",
        "section",
        "The endpoints, 1 call with its real answer, and the status codes",
        ("Table", "Badge", "CopyButton", "Callout"),
        "Compositions/Data/Examples/API reference",
    ),
    Block(
        "data-table",
        "section",
        "Rows of data with a filter, and a note that opens under a row",
        ("FilterBar", "Table"),
        "Examples/Live docs",
    ),
    Block(
        "questions",
        "section",
        "Questions with an ID, an answer and its source, with a filter",
        ("FilterBar", "Section", "Link"),
        "Compositions/Content/Examples/Questions",
    ),
    Block(
        "document-list",
        "section",
        "The documents of the project as links to their pages",
        ("List", "Link"),
        "Examples/Live docs",
    ),
    Block(
        "document-page",
        "page",
        "The page of 1 document, with the list of all documents",
        ("Frame", "AppNav", "Breadcrumbs", "Markdown", "Toc", "PageFoot"),
        "Examples/Live docs",
    ),
)
NAMES = tuple(block.name for block in BLOCKS)
SECTION_BLOCKS = frozenset(block.name for block in BLOCKS if block.place == "section")


@dataclass(frozen=True)
class Library:
    name: str
    version: str
    facts: Path

    @property
    def components(self) -> frozenset[str]:
        return frozenset(path.stem for path in self.facts.glob("*.md") if path.stem[:1].isupper())


def _version(folder: Path) -> str:
    try:
        data = json.loads((folder / "package.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    return str(data.get("version", "")) if isinstance(data, dict) else ""


def libraries(root: Path) -> list[Library]:
    found = []
    for name in LIBRARIES:
        for folder in (root, *root.parents):
            place = folder / "node_modules" / f"{SCOPE}{name}"
            if (place / FACTS / "index.md").is_file():
                found.append(Library(name, _version(place), place / FACTS))
                break
    return found


def _lost(root: Path, library: Library) -> list[str]:
    index, have = rel(root, library.facts / "index.md"), library.components
    return [
        f'BL-01 {index}:1 the block "{block.name}" needs the {name}, and the facts do not have it'
        for block in BLOCKS
        for name in block.components
        if name not in have
    ]


def _pattern(root: Path, library: Library) -> str:
    if (library.facts / PATTERN).is_file():
        return f"pattern: {rel(root, library.facts / PATTERN)} wins over this list"
    return f"pattern: the facts of {library.name} have no pattern for live docs, so this list applies"


def report(root: Path) -> tuple[list[str], bool]:
    found = libraries(root)
    if not found:
        names = ", ".join(f"{SCOPE}{name}" for name in LIBRARIES)
        return [f"BL-02 no package with facts in {root.name} or above it: {names}", "blocks: nothing checked"], False
    lines = [f"library: {SCOPE}{one.name} {one.version}, facts in {rel(root, one.facts)}" for one in found]
    lines += [f"{block.name}: {', '.join(block.components)}" for block in BLOCKS]
    lost = [line for one in found for line in _lost(root, one)]
    lines += [*lost, *(_pattern(root, one) for one in found)]
    parts = {name for block in BLOCKS for name in block.components}
    lines.append(f"blocks: {len(BLOCKS)} blocks, {len(parts)} components, {len(lost)} not in the facts")
    return lines, not lost
