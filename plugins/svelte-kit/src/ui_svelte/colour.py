from __future__ import annotations

import colorsys
import math
import re
from dataclasses import dataclass

from ui_svelte.colour_names import NAMES
from ui_svelte.oklch import FULL_CHROMA, srgb

HEX = re.compile(r"#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", re.I)
CALL = re.compile(r"(rgb|hsl)a?\(\s*([^()]*?)\s*\)", re.I)
OKLCH = re.compile(r"oklch\(\s*([^(),]*?)\s*\)")
NUMBER = re.compile(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?")
ANGLES = {"": 1.0, "deg": 1.0, "turn": 360.0, "grad": 0.9, "rad": 180 / math.pi}
LINEAR_LIMIT = 0.04045


@dataclass(frozen=True)
class Colour:
    red: float
    green: float
    blue: float
    alpha: float = 1.0


def _clamp(value: float) -> float:
    return min(1.0, max(0.0, value))


def _number(text: str, units: dict[str, float]) -> float | None:
    found = NUMBER.match(text)
    scale = units.get(text[found.end() :].lower()) if found else None
    return float(found.group()) * scale if found and scale is not None else None


def _hex(digits: str) -> Colour:
    wide = digits if len(digits) > 4 else "".join(char * 2 for char in digits)
    parts = [int(wide[at : at + 2], 16) / 255 for at in range(0, len(wide), 2)]
    return Colour(*parts)


def _parts(body: str) -> list[str]:
    if "," in body:
        return [part.strip() for part in body.split(",")]
    main, slash, alpha = body.partition("/")
    return [*main.split(), *([alpha.strip()] if slash else [])]


def _call(kind: str, body: str) -> Colour | None:
    parts = _parts(body)
    if len(parts) not in (3, 4):
        return None
    percent = {"%": 0.01}
    alpha = _number(parts[3], {"": 1.0, **percent}) if len(parts) == 4 else 1.0
    if kind == "rgb":
        found = [_number(part, {"": 1 / 255, **percent}) for part in parts[:3]]
    else:
        found = [_number(parts[0], ANGLES), *(_number(part, {"": 0.01, **percent}) for part in parts[1:3])]
    first, second, third = found
    if first is None or second is None or third is None or alpha is None:
        return None
    if kind == "hsl":
        first, second, third = colorsys.hls_to_rgb(first / 360 % 1, _clamp(third), _clamp(second))
    return Colour(_clamp(first), _clamp(second), _clamp(third), _clamp(alpha))


def _oklch(body: str) -> Colour | None:
    parts = ["0" if part == "none" else part for part in _parts(body)]
    if len(parts) not in (3, 4):
        return None
    share = {"": 1.0, "%": 0.01}
    lightness, hue = _number(parts[0], share), _number(parts[2], ANGLES)
    chroma = _number(parts[1], {"": 1.0, "%": FULL_CHROMA / 100})
    alpha = _number(parts[3], share) if len(parts) == 4 else 1.0
    if lightness is None or chroma is None or hue is None or alpha is None:
        return None
    found = srgb(_clamp(lightness), max(0.0, chroma), hue)
    return Colour(*found, _clamp(alpha)) if found else None


def parse(text: str) -> Colour | None:
    value = text.strip().lower()
    if value == "transparent":
        return Colour(0, 0, 0, 0)
    found = HEX.fullmatch(f"#{NAMES[value]}" if value in NAMES else value)
    if found:
        return _hex(found.group(1))
    polar = OKLCH.fullmatch(value)
    if polar:
        return _oklch(polar.group(1))
    call = CALL.fullmatch(value)
    return _call(call.group(1), call.group(2)) if call else None


def over(front: Colour, ground: Colour) -> Colour:
    def mix(top: float, below: float) -> float:
        return top * front.alpha + below * (1 - front.alpha)

    return Colour(mix(front.red, ground.red), mix(front.green, ground.green), mix(front.blue, ground.blue))


def _linear(value: float) -> float:
    return value / 12.92 if value <= LINEAR_LIMIT else ((value + 0.055) / 1.055) ** 2.4


def luminance(colour: Colour) -> float:
    return 0.2126 * _linear(colour.red) + 0.7152 * _linear(colour.green) + 0.0722 * _linear(colour.blue)


def contrast(front: Colour, ground: Colour) -> float:
    first, second = luminance(over(front, ground)), luminance(ground)
    return (max(first, second) + 0.05) / (min(first, second) + 0.05)


def shown(ratio: float) -> str:
    return f"{math.floor(ratio * 100 + 1e-9) / 100:.2f}"
