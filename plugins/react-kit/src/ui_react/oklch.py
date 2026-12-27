from __future__ import annotations

import math

FULL_CHROMA = 0.4
EDGE = 0.5 / 255
LMS = (
    (1.0, 0.3963378, 0.2158038),
    (1.0, -0.1055613, -0.0638542),
    (1.0, -0.0894842, -1.2914855),
)
RGB = (
    (4.0767417, -3.3077116, 0.2309699),
    (-1.2684380, 2.6097574, -0.3413194),
    (-0.0041961, -0.7034186, 1.7076147),
)
Three = tuple[float, float, float]


def _times(rows: tuple[Three, Three, Three], column: Three) -> Three:
    first, second, third = (sum(a * b for a, b in zip(row, column, strict=True)) for row in rows)
    return first, second, third


def _encoded(value: float) -> float:
    return 12.92 * value if value <= 0.0031308 else float(1.055 * value ** (1 / 2.4) - 0.055)


def srgb(lightness: float, chroma: float, hue: float) -> Three | None:
    angle = math.radians(hue)
    long, medium, short = _times(LMS, (lightness, chroma * math.cos(angle), chroma * math.sin(angle)))
    red, green, blue = (_encoded(value) for value in _times(RGB, (long**3, medium**3, short**3)))
    if min(red, green, blue) < -EDGE or max(red, green, blue) > 1 + EDGE:
        return None
    return min(1.0, max(0.0, red)), min(1.0, max(0.0, green)), min(1.0, max(0.0, blue))
