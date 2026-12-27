from __future__ import annotations

import colorsys
import math
import re
from dataclasses import dataclass

from ui_principles.inputs import BadInput
from ui_principles.oklch import FULL_CHROMA, srgb

HEX = re.compile(r"#?([0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")
FUNCTION = re.compile(r"(rgba?|hsla?|oklch)\(([^()]*)\)", re.I)
NUMBER = re.compile(r"([0-9]+(?:\.[0-9]+)?|\.[0-9]+)(%?)")
ANGLE = re.compile(r"([+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+))(deg|turn|grad|rad)?", re.I)
TURNS = {"": 360.0, "deg": 360.0, "turn": 1.0, "grad": 400.0, "rad": 2 * math.pi}
NONE = "none"
FORMS = "hex with 3, 4, 6 or 8 digits, rgb(), hsl() or oklch()"
KNEE = 0.04045


@dataclass(frozen=True)
class Colour:
    red: float
    green: float
    blue: float
    alpha: float = 1.0

    @property
    def solid(self) -> bool:
        return self.alpha == 1.0

    @property
    def channels(self) -> tuple[float, float, float]:
        return self.red, self.green, self.blue


def _hex(digits: str) -> Colour:
    pairs = [d * 2 for d in digits] if len(digits) < 6 else [digits[i : i + 2] for i in range(0, len(digits), 2)]
    return Colour(*(int(pair, 16) / 255 for pair in pairs))


def _number(text: str, top: float) -> float:
    found = NUMBER.fullmatch(text.strip())
    if found is None:
        raise ValueError(text)
    value = float(found.group(1)) / (100 if found.group(2) else top)
    if value > 1:
        raise ValueError(text)
    return value


def _split(inner: str) -> tuple[list[str], str]:
    if "," in inner:
        parts = inner.split(",")
        return parts[:3], ",".join(parts[3:]) if len(parts) > 3 else "1"
    front, slash, alpha = inner.partition("/")
    return front.split(), alpha if slash else "1"


def _rgb(channels: list[str]) -> tuple[float, float, float]:
    if len({part.strip().endswith("%") for part in channels}) != 1:
        raise ValueError(channels)
    red, green, blue = (_number(part, 255) for part in channels)
    return red, green, blue


def _turn(text: str) -> float:
    if text.strip().lower() == NONE:
        return 0.0
    found = ANGLE.fullmatch(text.strip())
    if found is None:
        raise ValueError(text)
    return float(found.group(1)) / TURNS[(found.group(2) or "").lower()]


def _part(text: str, top: float) -> float:
    return 0.0 if text.strip().lower() == NONE else _number(text, top)


def _hsl(channels: list[str]) -> tuple[float, float, float]:
    hue, saturation, lightness = channels
    return colorsys.hls_to_rgb(_turn(hue) % 1, _part(lightness, 100), _part(saturation, 100))


def _oklch(channels: list[str]) -> tuple[float, float, float] | None:
    lightness, chroma, hue = channels
    scale = FULL_CHROMA if chroma.endswith("%") else 1.0
    return srgb(_part(lightness, 1), _part(chroma, 1) * scale, _turn(hue) * 360)


def _function(kind: str, inner: str) -> Colour | None:
    channels, alpha = _split(inner)
    if len(channels) != 3 or ("," in inner and (kind == "oklch" or NONE in inner.lower())):
        raise ValueError(inner)
    read = {"rgb": _rgb, "hsl": _hsl, "oklch": _oklch}[kind]
    found, opacity = read(channels), _number(alpha, 1)
    return Colour(*found, opacity) if found else None


def parse(text: str) -> Colour:
    value = text.strip()
    digits, function = HEX.fullmatch(value), FUNCTION.fullmatch(value)
    if digits:
        return _hex(digits.group(1))
    unread = f"cannot read the colour '{text}': use {FORMS}"
    if function is None:
        raise BadInput(unread)
    try:
        found = _function(function.group(1).lower().rstrip("a"), function.group(2))
    except ValueError as exc:
        raise BadInput(unread) from exc
    if found is None:
        raise BadInput(
            f"the colour '{text}' is outside sRGB, and each screen shows it differently: use one inside sRGB"
        )
    return found


def blend(front: Colour, ground: Colour) -> Colour:
    red, green, blue = (
        f * front.alpha + g * (1 - front.alpha) for f, g in zip(front.channels, ground.channels, strict=True)
    )
    return Colour(red, green, blue)


def _linear(channel: float) -> float:
    return channel / 12.92 if channel <= KNEE else float(((channel + 0.055) / 1.055) ** 2.4)


def luminance(colour: Colour) -> float:
    red, green, blue = (_linear(channel) for channel in colour.channels)
    return (2126 * red + 7152 * green + 722 * blue) / 10000


def ratio(one: Colour, two: Colour) -> float:
    dark, light = sorted((luminance(one), luminance(two)))
    return (light + 0.05) / (dark + 0.05)


def hex_text(colour: Colour) -> str:
    return "#" + "".join(f"{round(channel * 255):02x}" for channel in colour.channels)
