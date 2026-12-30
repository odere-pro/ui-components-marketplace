from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Callable, Iterator
from pathlib import Path
from urllib.parse import urlsplit

from ui_docs.blocks import SECTION_BLOCKS
from ui_docs.files import Place, plural, rel
from ui_docs.rule import Finding
from ui_docs.spec_file import FRAMEWORKS, KINDS, NEEDED, NONE, TITLES, WAYS, Spec, load

CARDS = (2, 4)
PARTS = len(KINDS) - 1
VAGUE = re.compile(r"\b(should|could|better|improve|nicer?|shorter|longer|clean|proper|good)\b", re.I)
HOSTS = frozenset({"github.com", "www.github.com"})
Check = Callable[[Spec, Path], Iterator[tuple[str, int, str]]]


def _file(spec: Spec, root: Path) -> Iterator[tuple[str, int, str]]:
    for line, text in spec.faults:
        yield "SP-01", line, text
    if spec.framework and spec.framework not in FRAMEWORKS:
        yield "SP-02", 1, f'the framework is "{spec.framework}", and it is 1 of {", ".join(FRAMEWORKS)}'


def _thread(spec: Spec, root: Path) -> Iterator[tuple[str, int, str]]:
    kinds = [part.kind for part in spec.parts]
    for part in spec.parts:
        if part.kind not in KINDS:
            yield "SP-03", part.line, f'the kind "{part.kind}" is not in the thread: {", ".join(KINDS)}'
    for kind, count in Counter(kinds).items():
        if kind in KINDS and count > 1:
            line = [part.line for part in spec.parts if part.kind == kind][1]
            yield "SP-03", line, f'the kind "{kind}" is in the spec {count} times, and each kind is 1 part'
    for kind in NEEDED:
        if kind not in kinds:
            yield "SP-03", 1, f'the spec has no part of the kind "{kind}"'
    known = [kind for kind in kinds if kind in KINDS]
    if known != sorted(known, key=KINDS.index):
        yield "SP-03", 1, f"the parts are not in the order of the thread: {', '.join(KINDS)}"
    if len(spec.numbered) > PARTS:
        text = f"the spec has {len(spec.numbered)} numbered parts, and the thread has {PARTS} or less"
        yield "SP-03", spec.numbered[PARTS].line, f"{text}: make the content a section or a document page"


def _titles(spec: Spec, root: Path) -> Iterator[tuple[str, int, str]]:
    for part in spec.parts:
        wanted = TITLES.get(part.kind)
        if wanted and part.title != wanted:
            yield (
                "SP-04",
                part.line,
                f'the part "{part.kind}" has the title "{part.title}", and its title is "{wanted}"',
            )
        elif not part.title.strip() and part.kind in KINDS:
            yield "SP-04", part.line, f'the part "{part.kind}" has no title'


def _blocks(spec: Spec, root: Path) -> Iterator[tuple[str, int, str]]:
    for part in spec.parts:
        if part.kind == "landing" and part.sections:
            yield "SP-05", part.sections[0].line, "the landing has a section, and it holds only the title and the cards"
        if part.kind != "landing" and part.kind in KINDS and not part.sections:
            yield "SP-05", part.line, f'the part "{part.kind}" has no section'
    for section in spec.sections:
        if not section.title.strip():
            yield "SP-05", section.line, "a section has no title"
        if section.block not in SECTION_BLOCKS:
            names = ", ".join(sorted(SECTION_BLOCKS))
            yield "SP-05", section.line, f'the block "{section.block}" is not a block of a section: {names}'


def _sources(spec: Spec, root: Path) -> Iterator[tuple[str, int, str]]:
    seen: dict[tuple[str, str], int] = {}
    for section in spec.sections:
        if not section.source.strip():
            yield "SP-06", section.line, f'the section "{section.title}" has no source'
            continue
        if not (root / section.source).exists():
            yield "SP-06", section.line, f"the source {section.source} is not in the project"
        key = (section.block, section.source)
        if key in seen:
            text = f"the block {section.block} with the source {section.source} is also at line {seen[key]}"
            yield "SP-07", section.line, f"{text}: show a fact 1 time, and link to it"
        seen.setdefault(key, section.line)


def targets(spec: Spec) -> set[str]:
    return {part.kind for part in spec.numbered} | {section.id for section in spec.sections}


def _landing(spec: Spec, root: Path) -> Iterator[tuple[str, int, str]]:
    for part in spec.parts:
        if part.kind != "landing":
            if part.cards:
                yield "SP-08", part.cards[0].line, f'the part "{part.kind}" has a card, and only the landing has cards'
            continue
        low, high = CARDS
        if not low <= len(part.cards) <= high:
            yield "SP-08", part.line, f"the landing has {plural(len(part.cards), 'card')}, and it needs {low} to {high}"
        for card in part.cards:
            if card.target not in targets(spec):
                yield (
                    "SP-08",
                    card.line,
                    f'the card "{card.title}" goes to "{card.target}", which is no part and no section',
                )


def _questions(spec: Spec, root: Path) -> Iterator[tuple[str, int, str]]:
    for section in spec.sections:
        path = root / section.source
        if section.block != "questions" or not path.is_file():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = None
        rows = data.get("questions") if isinstance(data, dict) else data
        if not isinstance(rows, list) or not rows or not all(isinstance(row, dict) for row in rows):
            yield "SP-09", section.line, f"{section.source} is not a JSON list of questions"
            continue
        lost = [str(row.get("id", at + 1)) for at, row in enumerate(rows) if not str(row.get("source", "")).strip()]
        if lost:
            yield (
                "SP-09",
                section.line,
                f"{plural(len(lost), 'question')} of {section.source} with no source: {', '.join(lost)}",
            )


def _ways(spec: Spec, root: Path) -> Iterator[tuple[str, int, str]]:
    ids = {section.id for section in spec.sections}
    for way in WAYS:
        value = spec.covers.get(way, "")
        if not value:
            yield "SP-10", 1, f'the table "covers" has no "{way}": give the id of its section, or "{NONE}"'
        elif value != NONE and value not in ids:
            yield "SP-10", 1, f'"{way}" of the table "covers" names "{value}", which is no section'
    for way in spec.covers:
        if way not in WAYS:
            yield "SP-10", 1, f'the table "covers" has the key "{way}", and its keys are {", ".join(WAYS)}'


def _ids(spec: Spec, root: Path) -> Iterator[tuple[str, int, str]]:
    seen: dict[str, int] = dict.fromkeys(KINDS, 0)
    for section in spec.sections:
        if not section.id:
            continue
        if section.id in seen:
            where = f"line {seen[section.id]}" if seen[section.id] else "a part"
            yield "SP-11", section.line, f'the id "{section.id}" is also the id of {where}'
        seen.setdefault(section.id, section.line)


CHECKS: tuple[Check, ...] = (_file, _thread, _titles, _blocks, _sources, _landing, _questions, _ways, _ids)


def broken(spec: Spec) -> bool:
    return any(True for check in (_file, _thread, _titles) for _ in check(spec, spec.path.parent))


def notes(spec: Spec, name: str) -> list[str]:
    out = []
    hosts = [urlsplit(link.href).netloc.lower() for link in spec.links]
    if not spec.links:
        out.append("note: the spec has no outside link. Ask the owner for the links of the left column")
    elif all(host in HOSTS for host in hosts):
        out.append(
            "note: the only outside link is the repository. Ask the owner for the other links of the left column"
        )
    for section in spec.sections:
        for text in section.accept:
            hit = VAGUE.search(text)
            if hit:
                where = f"{name}:{section.line}"
                out.append(f'note: {where} the acceptance line has the word "{hit[0]}". Give the case and its value')
    return out


def name(spec: Spec, root: Path) -> str:
    return rel(root, spec.path) if spec.path.is_relative_to(root) else spec.path.name


def findings(spec: Spec, root: Path) -> list[Finding]:
    found = {
        Finding(code, Place(name(spec, root), line), text) for check in CHECKS for code, line, text in check(spec, root)
    }
    return sorted(found, key=lambda finding: finding.order)


def report(path: Path, root: Path) -> tuple[list[str], bool]:
    spec = load(path)
    found, noted = findings(spec, root), notes(spec, name(spec, root))
    total = f"{plural(len(spec.numbered), 'numbered part')}, {plural(len(spec.sections), 'section')}"
    total = f"spec: {total}, {plural(len(found), 'finding')}, {plural(len(noted), 'note')}"
    return [*(finding.text() for finding in found), *noted, total], not found
