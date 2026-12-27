from __future__ import annotations

import pytest

from ui_principles.oklch import srgb


@pytest.mark.req("DP-01")
@pytest.mark.parametrize("lightness", [0.0, 0.25, 0.5, 0.75, 1.0])
def test_a_colour_with_no_chroma_is_grey_for_each_hue(lightness: float) -> None:
    for hue in (0, 90, 200):
        found = srgb(lightness, 0, hue)
        assert found is not None
        assert max(found) - min(found) < 0.0001
        assert min(found) >= 0 and max(found) <= 1


@pytest.mark.req("DP-01")
@pytest.mark.parametrize(("chroma", "inside"), [(0.2577, True), (0.262, False)])
def test_red_is_the_edge_of_srgb(chroma: float, inside: bool) -> None:
    assert (srgb(0.628, chroma, 29.23) is not None) is inside
