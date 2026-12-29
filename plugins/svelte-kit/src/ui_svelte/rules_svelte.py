from __future__ import annotations

import re
from collections.abc import Iterator

from ui_svelte.app import File
from ui_svelte.catalog import BINDS, Catalog, Component
from ui_svelte.markup import Attribute
from ui_svelte.rule import Finding, at

PLACE = re.compile(r"\{\s*([A-Za-z_$][\w$]*)\s*\}")
CAPITAL = re.compile(r"on.*[A-Z]")
THIS = "bind:this"


def _names(items: frozenset[str]) -> str:
    return ", ".join(sorted(items)) or "none"


def lost_content(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag in file.page.tags:
        slot, parent = tag.get("slot"), tag.parents[-1] if tag.parents else ""
        if slot and parent in file.components:
            message = f"is lost, because {parent} reads no slot attribute: use {{#snippet {slot.value}()}}"
            yield at("SV-12", file, tag.offset, f'<{tag.name}> with slot="{slot.value}" {message}')
    for snippet in file.page.snippets:
        known = facts.get(file.components.get(snippet.parent, ""))
        if known and snippet.name not in known.slots | frozenset(known.props):
            message = f"{known.name} has no snippet {snippet.name}, so its content is lost"
            yield at("SV-12", file, snippet.offset, f"{message}: it knows {_names(known.slots)}")


def _event(item: Attribute, known: Component) -> str:
    names = {f"on{event}" for event in known.events}
    if item.name.startswith("on:"):
        event = item.name[3:].split("|")[0]
        return next((name for name in names if name.lower() == f"on{event}".lower()), f"on{event}")
    if item.name in names or not item.name.startswith("on"):
        return ""
    same = next((name for name in names if name.lower() == item.name.lower()), "")
    return same or (item.name.lower() if CAPITAL.match(item.name) else "")


def silent_listeners(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag, name in file.used():
        known = facts.get(name)
        for item in tag.attributes if known else ():
            wanted = _event(item, known) if known and item.name not in known.removed else ""
            if wanted:
                yield at("SV-13", file, tag.offset, f"<{tag.name}> has {item.name}, and it never runs: write {wanted}")


def silent_bindings(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag, name in file.used():
        known = facts.get(name)
        ways = ", ".join(f"{BINDS}{prop}" for prop in sorted(known.binds)) if known else ""
        advice = f"write {ways}" if ways else "read it from the form or an event"
        allowed = {THIS} | {f"{BINDS}{prop}" for prop in known.binds | known.removed.keys()} if known else set()
        for item in tag.attributes if known else ():
            if item.name.startswith(BINDS) and item.name not in allowed:
                message = f"<{tag.name}> has {item.name}, and no value comes back: {advice}"
                yield at("SV-13", file, tag.offset, message)


def _written(file: File, name: str) -> bool:
    page = file.page
    scripts = [page.text[slice(*tag.body)] for tag in page.blocks("script")]
    heads = [item.text for item in page.code if item.text.startswith(("#", ":", "@const"))]
    return any(re.search(rf"(?<![\w$]){re.escape(name)}(?![\w$])", text) for text in (*scripts, *heads))


def places_in_quotes(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag, name in file.used():
        known = facts.get(name)
        for item in tag.attributes if known else ():
            prop = known.props.get(item.name) if known and item.quoted else None
            for word in PLACE.findall(item.value) if prop else ():
                if prop and (f"{{{word}}}" in prop.help or not _written(file, word)):
                    message = f"Svelte reads {{{word}}} in quotes as code: write {prop.name}={{'…'}}"
                    yield at("SV-14", file, tag.offset, f"<{tag.name}> has {prop.name}, and {message}")
                    break


RULES = (lost_content, silent_listeners, silent_bindings, places_in_quotes)
