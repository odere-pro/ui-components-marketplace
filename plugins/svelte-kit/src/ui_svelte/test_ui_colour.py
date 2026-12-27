from __future__ import annotations

import pytest

from ui_svelte.colour import Colour, contrast, over, parse, shown
from ui_svelte.oklch import srgb

pytestmark = pytest.mark.req("SS-05")

OKLCH = ["oklch(0.7 0.4 150)", "oklch(0.7, 0.1, 30)", "oklch(0.7 0.1)", "oklch(0.7 0.1 30px)", "oklch(from red l c h)"]


def _hex(colour: Colour | None) -> str:
    assert colour is not None
    parts = [colour.red, colour.green, colour.blue, colour.alpha]
    return "".join(f"{round(part * 255):02x}" for part in parts)


@pytest.mark.parametrize(
    ("text", "wanted"),
    [
        ("#fff", "ffffffff"),
        ("#0F08", "00ff0088"),
        ("#d96629", "d96629ff"),
        ("#d9662980", "d9662980"),
        ("White", "ffffffff"),
        ("rebeccapurple", "663399ff"),
        ("transparent", "00000000"),
        ("rgb(217, 102, 41)", "d96629ff"),
        ("rgba(217, 102, 41, 0.5)", "d9662980"),
        ("rgb(217 102 41 / 50%)", "d9662980"),
        ("rgb(100% 0% 0%)", "ff0000ff"),
        ("hsl(120, 100%, 25%)", "008000ff"),
        ("hsl(0.5turn 100% 50%)", "00ffffff"),
        ("oklch(51.975% 0.17686 142.495)", "008000ff"),
        ("oklch(100% 0 0)", "ffffffff"),
        ("OKLCH(0.55 37.5% 345deg / 50%)", "ac478580"),
        ("oklch(50% 0.2 270)", "3b51d3ff"),
        ("oklch(none none none)", "000000ff"),
        ("oklch(0.628 0.2577 29.23)", "ff0000ff"),
    ],
)
def test_a_colour_is_read(text: str, wanted: str) -> None:
    assert _hex(parse(text)) == wanted


@pytest.mark.parametrize(
    "text",
    ["", "lab(70% 0 0)", "color-mix(in srgb, red, blue)", "light-dark(#fff, #000)", "currentColor", "#12345", "10px"],
)
def test_a_value_that_is_not_known_gives_no_colour(text: str) -> None:
    assert parse(text) is None


@pytest.mark.parametrize(
    ("front", "ground", "ratio"),
    [("#000", "#fff", 21.0), ("#fff", "#fff", 1.0), ("#777", "#fff", 4.478), ("#595959", "#fff", 7.005)],
)
def test_the_contrast_agrees_with_the_known_ratios_of_wcag(front: str, ground: str, ratio: float) -> None:
    first, second = parse(front), parse(ground)
    assert first and second
    assert contrast(first, second) == pytest.approx(ratio, abs=0.001)
    assert contrast(second, first) == pytest.approx(ratio, abs=0.001)


def test_a_colour_with_alpha_goes_over_its_ground() -> None:
    black, white = Colour(0, 0, 0, 0.5), Colour(1, 1, 1)
    assert over(black, white) == Colour(0.5, 0.5, 0.5)
    assert contrast(black, white) == pytest.approx(contrast(Colour(0.5, 0.5, 0.5), white))


def test_a_ratio_is_never_rounded_up() -> None:
    assert [shown(4.4999), shown(4.5), shown(21.0)] == ["4.49", "4.50", "21.00"]


@pytest.mark.parametrize(
    "text", ["rgb(1 2)", "rgb(from red r g b)", "rgb(none 0 0)", "rgb(1px 2 3)", "inherit", *OKLCH]
)
def test_a_call_with_a_part_that_is_not_known_gives_no_colour(text: str) -> None:
    assert parse(text) is None


@pytest.mark.parametrize(("chroma", "inside"), [(0.2577, True), (0.262, False)])
def test_red_is_the_edge_of_srgb(chroma: float, inside: bool) -> None:
    assert (srgb(0.628, chroma, 29.23) is not None) is inside
