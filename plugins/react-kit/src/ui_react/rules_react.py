from __future__ import annotations

import re
from collections.abc import Iterator

from ui_react.app import File
from ui_react.catalog import Catalog, Component
from ui_react.markup import CHILDREN, CODE, TEXT, Attribute, Tag
from ui_react.rule import Finding, at

PLACE = re.compile(r"\{\s*([A-Za-z_$][\w$]*)\s*\}")
STATE = re.compile(r"\[\s*([A-Za-z_$][\w$]*)\s*,\s*([A-Za-z_$][\w$]*)\s*\]\s*=\s*(?:React\.)?useState\b")
QUOTED = re.compile(r"""(["'`]).*?\1""")
SILENT = re.compile(r"on:\w|on[a-z]")
CHANGE = "onChange"
EVENTS = """
BeforeInput Blur Change Click ContextMenu Copy Cut DoubleClick Drag DragEnd DragEnter DragLeave DragOver DragStart Drop
Focus Input Invalid KeyDown KeyUp Load MouseDown MouseEnter MouseLeave MouseMove MouseUp Paste PointerDown PointerEnter
PointerLeave PointerMove PointerUp Reset Scroll Select Submit Toggle TouchEnd TouchMove TouchStart Wheel
"""
NATIVE_EVENTS = {f"on{name}".lower(): f"on{name}" for name in EVENTS.split()}


def _names(items: frozenset[str]) -> str:
    return ", ".join(sorted(items)) or "none"


def _slot(file: File, facts: Catalog, tag: Tag) -> Iterator[Finding]:
    slot, parent = tag.get("slot"), tag.parents[-1] if tag.parents else ""
    if slot and tag.via == CHILDREN and facts.get(file.components.get(parent, "")):
        message = f"is not in that place, because {parent} reads no slot attribute: use the prop {slot.value}"
        yield at("RK-12", file, tag.offset, f'<{tag.name}> with slot="{slot.value}" {message}')


def lost_content(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag in file.page.tags:
        yield from _slot(file, facts, tag)
    for tag, name in file.used():
        known = facts.get(name)
        if known is None:
            continue
        if tag.filled and CHILDREN not in known.content:
            message = f"has content between its tags, and {name} does not show it: it knows {_names(known.slots)}"
            yield at("RK-12", file, tag.offset, f"<{tag.name}> {message}")
        for item in tag.attributes:
            if item.markup and item.name not in known.content and not item.name.startswith("on"):
                message = f"{name} has no prop {item.name}, so its content is lost: it knows {_names(known.slots)}"
                yield at("RK-12", file, tag.offset, message)


def _listener(name: str, known: Component | None) -> str:
    own = {item.lower(): item for item in known.listeners} if known else {}
    if not SILENT.match(name):
        return own.get(name.lower(), name)
    event = name[3:] if name.startswith("on:") else name[2:]
    key = f"on{event}".lower()
    return own.get(key) or NATIVE_EVENTS.get(key) or f"on{event[:1].upper()}{event[1:]}"


def silent_listeners(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag in file.page.tags:
        known = facts.get(file.components.get(tag.name, ""))
        if (tag.component and known is None) or "-" in tag.name:
            continue
        for item in tag.attributes:
            wanted = _listener(item.name, known) if item.name.startswith("on") else item.name
            if wanted != item.name and item.name not in (known.content if known else ()):
                yield at("RK-13", file, tag.offset, f"<{tag.name}> has {item.name}, and it never runs: write {wanted}")


def _value_faults(tag: Tag, known: Component, states: dict[str, str]) -> Iterator[str]:
    change = tag.get(CHANGE)
    if change and change.value in states.values():
        yield f"gives the event to {change.value}: write {CHANGE}={{(_, value) => {change.value}(value)}}"
    if change is None and not tag.spread:
        for name in sorted(known.held):
            item = tag.get(name)
            if item and item.kind == CODE and item.value in states:
                first = f"default{name[0].upper()}{name[1:]}"
                yield f"has {name}={{{item.value}}} and no {CHANGE}, so the state stays old: add it, or use {first}"


def lost_values(file: File, facts: Catalog) -> Iterator[Finding]:
    states = dict(STATE.findall(file.code))
    for tag, name in file.used():
        known = facts.get(name)
        for message in _value_faults(tag, known, states) if known and known.held else ():
            yield at("RK-13", file, tag.offset, f"<{tag.name}> {message}")


def _written(file: File, word: str) -> bool:
    outside = QUOTED.sub(" ", file.code)
    return re.search(rf"(?<![\w$.]){re.escape(word)}(?![\w$])", outside) is not None


def _text_place(file: File, known: Component, item: Attribute) -> str:
    prop = known.props.get(item.name)
    if prop is None or item.kind != TEXT:
        return ""
    words = (word for word in PLACE.findall(item.value) if f"{{{word}}}" not in prop.help)
    return next((word for word in words if _written(file, word)), "")


def places_in_quotes(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag, name in file.used():
        known = facts.get(name)
        for item in tag.attributes if known else ():
            word = _text_place(file, known, item) if known else ""
            if word:
                message = f"React shows {{{word}}} as text: write {item.name}={{`…${{{word}}}…`}}"
                yield at("RK-14", file, tag.offset, f"<{tag.name}> has {item.name}, and {message}")


RULES = (lost_content, silent_listeners, lost_values, places_in_quotes)
