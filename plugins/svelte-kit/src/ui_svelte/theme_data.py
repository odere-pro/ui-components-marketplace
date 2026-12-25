from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ui_svelte.colour import Colour, contrast, over, parse
from ui_svelte.files import BadInput, read

LAYER_ORDER = "@layer reset, tokens, base, components;"
PLACES = {
    "shared": ((":root", ""),),
    "dark": (("[data-mode='dark']", ""), (":root:not([data-mode])", "")),
    "light": (("[data-mode='light']", ""), (":root:not([data-mode])", "(prefers-color-scheme: light)")),
}


@dataclass(frozen=True)
class Ground:
    name: str
    alpha: float | None = None
    below: str = ""


@dataclass(frozen=True)
class Pair:
    name: str
    front: str
    ground: Ground
    need: float

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(filter(None, (self.front, self.ground.name, self.ground.below)))


@dataclass(frozen=True)
class Theme:
    shared: dict[str, str]
    dark: dict[str, str]
    light: dict[str, str]
    pairs: tuple[Pair, ...]

    @property
    def names(self) -> frozenset[str]:
        return frozenset({*self.shared, *self.dark, *self.light})

    def css(self) -> str:
        blocks = [LAYER_ORDER]
        for table, places in PLACES.items():
            body = "".join(f"{name}: {value};" for name, value in getattr(self, table).items())
            for selector, media in places:
                rule = f"{selector} {{{body}}}"
                blocks.append(f"@layer tokens {{{f'@media {media} {{{rule}}}' if media else rule}}}")
        return "\n".join(blocks)


def _ground(data: Any) -> Ground:
    if isinstance(data, str):
        return Ground(data)
    return Ground(str(data["ink"]), float(data["alpha"]), str(data["over"]))


def _texts(data: Any) -> dict[str, str]:
    return {str(key): str(value) for key, value in data.items()}


def load(path: Path) -> Theme:
    try:
        data = json.loads(read(path))
        pairs = tuple(
            Pair(str(item["name"]), str(item["fg"]), _ground(item["bg"]), float(item["need"])) for item in data["pairs"]
        )
        modes = data["modes"]
        theme = Theme(_texts(data["shared"]), _texts(modes["dark"]), _texts(modes["light"]), pairs)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise BadInput(f"{path.name} has a shape that this command does not know ({type(exc).__name__})") from None
    if not theme.pairs:
        raise BadInput(f"{path.name} has no pair")
    return theme


def _solid(colours: dict[str, Colour], ground: Ground) -> Colour | None:
    first = colours[ground.name]
    if ground.alpha is None:
        return first if first.alpha == 1 else None
    below = colours[ground.below]
    ink = Colour(first.red, first.green, first.blue, first.alpha * ground.alpha)
    return over(ink, below) if below.alpha == 1 else None


def ratio(pair: Pair, texts: dict[str, str]) -> tuple[float | None, str]:
    colours: dict[str, Colour] = {}
    for name in pair.names:
        colour = parse(texts[name])
        if colour is None:
            return None, f"cannot read the value `{texts[name]}` of {name}"
        colours[name] = colour
    ground = _solid(colours, pair.ground)
    if ground is None:
        return None, f"the ground {pair.ground.below or pair.ground.name} is not opaque"
    return contrast(colours[pair.front], ground), ""
