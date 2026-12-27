from __future__ import annotations

import re

from ui_react.markup import CODE, Tag

PAIR = re.compile(
    r"""(?:^|[{,])\s*(['"]?)([\w-]+)\1\s*:\s*(?:'([^']*)'|"([^"]*)"|`([^`]*)`|(-?\d*\.?\d+))\s*(?=[,}]|$)"""
)
CAPITAL = re.compile(r"[A-Z]")
UNITLESS = frozenset({"flex", "flex-grow", "flex-shrink", "line-height", "opacity", "order", "z-index", "font-weight"})


def _name(key: str) -> str:
    return key if key.startswith("--") else CAPITAL.sub(lambda found: f"-{found.group().lower()}", key)


def inline(tag: Tag) -> str:
    item = tag.get("style")
    if item is None or item.kind != CODE:
        return ""
    out = []
    for _, key, *texts, number in PAIR.findall(item.value):
        name = _name(key)
        unit = "" if name in UNITLESS or not number or float(number) == 0 else "px"
        out.append(f"{name}: {number + unit if number else next(filter(None, texts), '')}")
    return "; ".join(out)
