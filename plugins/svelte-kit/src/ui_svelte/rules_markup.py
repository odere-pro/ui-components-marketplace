from __future__ import annotations

import re
from collections.abc import Iterable, Iterator

from ui_svelte.app import File
from ui_svelte.catalog import Catalog
from ui_svelte.markup import CODE, FLAG, TEXT, Tag
from ui_svelte.packages import SVELTE
from ui_svelte.rule import Finding, at

PLAIN = {
    "button": ("Button",),
    "table": ("Table", "DataTable"),
    "dialog": ("Dialog",),
    "textarea": ("TextArea",),
    "progress": ("ProgressBar",),
    "figure": ("Figure",),
    "blockquote": ("Quote",),
    "hr": ("Divider",),
    "details": ("Disclosure",),
    "kbd": ("Kbd",),
    "meter": ("BarList", "BulletChart"),
}
INPUTS = {
    "checkbox": ("Checkbox",),
    "radio": ("OptionGroup", "Option"),
    "range": ("Slider",),
    "file": ("FileField",),
}
ROLES = {
    "menu": ("Menu",),
    "combobox": ("Autocomplete",),
    "slider": ("Slider",),
    "tablist": ("Tabs",),
    "progressbar": ("ProgressBar",),
    "dialog": ("Dialog",),
    "alertdialog": ("Dialog",),
    "tooltip": ("Tooltip",),
    "separator": ("Divider",),
}
NAVS = {"breadcrumb": ("Breadcrumbs",), "pagination": ("Pager",)}
FOCUS = ("tabindex", "tabIndex")
PARTS = {"menuitem": "Menu", "tab": "Tabs"}
WORD = re.compile(r"[A-Z]\w+")
HEADING = re.compile(r"h([1-6])")
NO_LABEL_NEEDED = frozenset({"hidden", "submit", "button", "reset", "image"})
NATIVE = frozenset({"disabled", "hidden", "id", "lang", "name", "open", "size", "title", "type", "value"})
CONTROLS = frozenset({"input", "select", "textarea"})
EVENT = re.compile(r"on[A-Za-z:]")
NAMES = ("aria-label", "aria-labelledby", "title")
IMAGES = frozenset({"img", "enhanced:img"})
ALTERNATIVE = "{:"


def _input(tag: Tag, facts: Catalog) -> tuple[str, ...]:
    kind = tag.get("type")
    if tag.spread or (kind and kind.kind == CODE):
        return ()
    value = kind.value.lower() if kind else "text"
    if value in INPUTS:
        return INPUTS[value]
    field = facts.get("Field")
    prop = field.props.get("type") if field else None
    return ("Field",) if prop and value in prop.choices else ()


def _select(tag: Tag, facts: Catalog) -> tuple[str, ...]:
    if tag.get("multiple"):
        return ("MultiSelect",)
    field = facts.get("Field")
    return ("Field",) if field and "options" in field.props else ("Select",)


def _held(tag: Tag, facts: Catalog) -> bool:
    role = tag.get("role")
    owner = PARTS.get(role.value) if role else None
    return owner in facts.names if owner else tag.name == "kbd" and "kbd" in tag.parents


def _by_role(tag: Tag) -> tuple[str, ...] | None:
    role = tag.get("role")
    value = role.value if role else ""
    if value == "separator" and (tag.name == "li" or any(tag.get(name) for name in FOCUS)):
        return ()
    if value == "dialog" and tag.get("popover"):
        return ("Popover",)
    return ROLES.get(value)


def _nav(tag: Tag) -> tuple[str, ...]:
    label = tag.get("aria-label") if tag.name == "nav" else None
    text = label.value.lower() if label and label.kind == TEXT else ""
    return next((names for word, names in NAVS.items() if word in text), ())


def _wanted(tag: Tag, facts: Catalog) -> tuple[str, ...]:
    by_role = _by_role(tag)
    if by_role is not None:
        return by_role
    if _held(tag, facts):
        return ()
    if tag.name == "input":
        return _input(tag, facts)
    if tag.name == "select":
        return _select(tag, facts)
    if tag.name == "button" and tag.get("hidden"):
        return ()
    return PLAIN.get(tag.name) or _nav(tag) or (("Popover", "Menu") if tag.get("popover") else ())


def plain_html(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag in file.page.tags:
        names = [name for name in _wanted(tag, facts) if name in facts.names]
        if names and not tag.component and "svg" not in tag.parents:
            yield at("SV-01", file, tag.offset, f"<{tag.name}> is plain HTML: use {' or '.join(names)}")


def library_class(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag in file.page.tags:
        item = None if tag.component else tag.get("class")
        found = facts.classes.search(item.value) if item else None
        if found:
            yield at("SV-04", file, tag.offset, f"<{tag.name}> has the class {found.group()}: use the component")


def _component_level(tag: Tag, facts: Catalog, name: str) -> int | None:
    known = facts.get(name)
    if known is None:
        return None
    if known.writes_h1:
        return 1
    if "omitTitle" in known.props and tag.given("omitTitle"):
        return None
    given = tag.get("level")
    if given:
        return int(given.value) if given.value.isdigit() else None
    return None if tag.spread else known.level


def levels(file: File, facts: Catalog) -> Iterator[tuple[Tag, int | None]]:
    for tag in file.page.tags:
        found = HEADING.fullmatch(tag.name)
        if found:
            yield tag, int(found.group(1))
        elif tag.name in file.components:
            known = facts.get(file.components[tag.name])
            if known is None or known.writes_h1 or "level" in known.props or "title" in known.props:
                yield tag, _component_level(tag, facts, file.components[tag.name])
        elif tag.component:
            yield tag, None


def _follows(file: File, before: Tag, tag: Tag) -> bool:
    if before.branch is None:
        return True
    return before.branch == tag.branch and ALTERNATIVE not in file.text[before.offset : tag.offset]


def headings(file: File, facts: Catalog) -> Iterator[Finding]:
    before: tuple[Tag, int | None] | None = None
    first: Tag | None = None
    for tag, level in levels(file, facts):
        if level == 1 and tag.branch is None:
            if first:
                yield at("SV-05", file, tag.offset, f"<{tag.name}> gives a second h1: a page has 1")
            first = first or tag
        if before and level and before[1] and level > before[1] + 1 and _follows(file, before[0], tag):
            yield at("SV-05", file, tag.offset, f"<{tag.name}> gives an h{level} after an h{before[1]}")
        before = (tag, level)


def _labelled(tag: Tag, targets: set[str], dynamic: bool) -> bool:
    if tag.spread or "label" in tag.parents:
        return True
    if any((item := tag.get(name)) and (item.value.strip() or item.kind == CODE) for name in NAMES):
        return True
    own = tag.get("id")
    if own is None:
        return False
    return own.kind == CODE or dynamic or own.value in targets


def _needs_label(tag: Tag) -> bool:
    kind = tag.get("type")
    return tag.name in CONTROLS and not (kind and kind.value.lower() in NO_LABEL_NEEDED)


def _wrapped(tag: Tag) -> bool:
    return any(name[0].isupper() for name in tag.parents)


def labels(file: File, _: Catalog) -> Iterator[Finding]:
    fors = [item for tag in file.page.tags if tag.name == "label" and (item := tag.get("for"))]
    targets = {item.value for item in fors if item.kind == TEXT}
    dynamic = any(item.kind == CODE for item in fors)
    for tag in file.page.tags:
        if _needs_label(tag) and not _labelled(tag, targets, dynamic) and not _wrapped(tag):
            yield at("SV-06", file, tag.offset, f"<{tag.name}> has no label")
        elif tag.name in IMAGES and tag.get("alt") is None and not tag.spread:
            yield at("SV-06", file, tag.offset, f"<{tag.name}> has no alt")


def _on(tag: Tag) -> bool:
    item = tag.get("seal")
    return item is not None and (item.kind == FLAG or (item.kind == CODE and item.value == "true"))


def with_seal(file: File, facts: Catalog) -> Iterable[Tag]:
    for tag, name in file.used():
        known = facts.get(name)
        if known and "seal" in known.props and tag.branch is None and _on(tag):
            yield tag


def seals(file: File, facts: Catalog) -> Iterator[Finding]:
    found = list(with_seal(file, facts))
    for tag in found[1:]:
        first = file.place(found[0].offset).line
        yield at("SV-07", file, tag.offset, f"<{tag.name}> is a second seal: line {first} has the first")


def _unknown(key: str, facts: Catalog) -> bool:
    return bool(re.fullmatch(r"[a-z]+[A-Z]\w*", key)) or (key in facts.props and key not in NATIVE)


def props(file: File, facts: Catalog) -> Iterator[Finding]:
    for tag, name in file.used():
        known = facts.get(name)
        if known is None:
            continue
        given = {item.name.removeprefix("bind:"): item for item in tag.attributes}
        missing = [prop.name for prop in known.props.values() if prop.required and prop.name not in given]
        if missing and not tag.spread:
            yield at("SV-08", file, tag.offset, f"<{tag.name}> has no {', '.join(missing)}: {name} needs it")
        for key, item in given.items():
            if key in known.removed:
                message = f"has the prop {key}, and the installed version removed it: {known.removed[key]}"
                yield at("SV-08", file, tag.offset, f"<{tag.name}> {message}")
            elif key not in known.props and _unknown(key, facts) and not EVENT.match(key):
                yield at("SV-08", file, tag.offset, f"<{tag.name}> has the prop {key}, and {name} does not know it")
            choices = known.props[key].choices if key in known.props else ()
            if choices and item.kind == TEXT and item.value not in choices:
                wanted = ", ".join(choices)
                yield at("SV-08", file, tag.offset, f"<{tag.name}> has {key} {item.value!r}: use one of {wanted}")


def unknown_component(file: File, facts: Catalog) -> Iterator[Finding]:
    for item in file.imports:
        name = item.path.removeprefix("@odere-pro/ui-components-kit-svelte/").removesuffix(".svelte")
        if item.path == f"@odere-pro/ui-components-kit-svelte/{name}.svelte" and name not in facts.names:
            yield at("SV-08", file, item.offset, f"{name} is not a component of the installed version")
        for word in WORD.findall(item.names) if item.path == SVELTE else ():
            if word in facts.names:
                yield at("SV-08", file, item.offset, f"import {word} from '{SVELTE}/{word}.svelte'")


RULES = (plain_html, library_class, headings, labels, seals, props, unknown_component)
