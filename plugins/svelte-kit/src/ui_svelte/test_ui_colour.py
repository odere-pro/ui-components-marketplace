from __future__ import annotations

import pytest

from ui_svelte.colour import Colour, contrast, over, parse, shown

pytestmark = pytest.mark.req("SS-05")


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
    ],
)
def test_a_colour_is_read(text: str, wanted: str) -> None:
    assert _hex(parse(text)) == wanted


@pytest.mark.parametrize(
    "text",
    ["", "oklch(0.7 0 0)", "color-mix(in srgb, red, blue)", "light-dark(#fff, #000)", "currentColor", "#12345", "10px"],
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


@pytest.mark.parametrize("text", ["rgb(1 2)", "rgb(from red r g b)", "rgb(none 0 0)", "rgb(1px 2 3)", "inherit"])
def test_a_call_with_a_part_that_is_not_known_gives_no_colour(text: str) -> None:
    assert parse(text) is None
