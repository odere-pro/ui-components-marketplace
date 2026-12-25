from __future__ import annotations

from pathlib import Path

import pytest

from ui_svelte.cascade import Cascade, Styles
from ui_svelte.states import STATES
from ui_svelte.theme_data import load

pytestmark = pytest.mark.req("SS-06")

ON = "--ui-color-on-seal"
LIGHT_MEDIA = "@media (prefers-color-scheme: light)"
A, B = "#aaaaaa", "#bbbbbb"
DARK, LIGHT = "#0d0d0d", "#ffffff"
EVERY = [A] * 6
DEFAULT = [DARK, LIGHT, DARK, DARK, LIGHT, LIGHT]
NO_GUARD = [DARK, A, DARK, A, A, LIGHT]
CASES: dict[str, tuple[str, list[str]]] = {
    "no style": ("", DEFAULT),
    "root": (f":root {{ {ON}: {A} }}", EVERY),
    "light attribute": (f"[data-mode='light'] {{ {ON}: {A} }}", [*DEFAULT[:4], A, A]),
    "light system, guarded": (f"{LIGHT_MEDIA} {{ :root:not([data-mode]) {{ {ON}: {A} }} }}", [DARK, A, *DEFAULT[2:]]),
    "light system, no guard": (f"{LIGHT_MEDIA} {{ :root {{ {ON}: {A} }} }}", NO_GUARD),
    "media in a rule": (f":root {{ {LIGHT_MEDIA} {{ {ON}: {A} }} }}", NO_GUARD),
    "html with the attribute": (f"html[data-mode=dark] {{ {ON}: {A} }}", [DARK, LIGHT, A, A, LIGHT, LIGHT]),
    "each attribute": (f"[data-mode] {{ {ON}: {A} }}", [DARK, LIGHT, A, A, A, A]),
    "not light": (f":root:not([data-mode='light']) {{ {ON}: {A} }}", [A, A, A, A, LIGHT, LIGHT]),
    "is": (f":is(:root, [data-mode='x']) {{ {ON}: {A} }}", EVERY),
    "nested": (f":root {{ {ON}: {A}; &[data-mode='light'] {{ {ON}: {B} }} }}", [A, A, A, A, B, B]),
    "print": (f"@media print {{ :root {{ {ON}: {A} }} }}", DEFAULT),
    "screen": (f"@media screen {{ :root {{ {ON}: {A} }} }}", EVERY),
    "not print": (f"@media not print {{ :root {{ {ON}: {A} }} }}", EVERY),
    "print or light": (f"@media print, (prefers-color-scheme: light) {{ :root {{ {ON}: {A} }} }}", NO_GUARD),
    "important": (f":root {{ {ON}: {A} !important }} :root {{ {ON}: {B} }}", EVERY),
    "specificity": (f"html:root {{ {ON}: {A} }} :root {{ {ON}: {B} }}", EVERY),
    "where has none": (f"html {{ {ON}: {A} }} :where(html:root) {{ {ON}: {B} }}", EVERY),
    "a guard is stronger": (f":root:not([data-mode]) {{ {ON}: {A} }} :root {{ {ON}: {B} }}", [A, A, B, B, B, B]),
    "order": (f":root {{ {ON}: {B} }} :root {{ {ON}: {A} }}", EVERY),
    "a new layer": (f"@layer x {{ :root {{ {ON}: {A} }} }}", EVERY),
    "no layer wins": (f":root {{ {ON}: {A} }} @layer x {{ :root:root {{ {ON}: {B} }} }}", EVERY),
    "the layer of the tokens": (f"@layer tokens {{ :root {{ {ON}: {A} }} }}", [DARK, LIGHT, A, A, A, A]),
    "the order of the layers": (
        f"@layer a, b; @layer b {{ :root {{ {ON}: {A} }} }} @layer a {{ :root {{ {ON}: {B} }} }}",
        EVERY,
    ),
    "important turns the layers": (
        f"@layer a {{ :root {{ {ON}: {A} !important }} }} :root {{ {ON}: {B} !important }}",
        EVERY,
    ),
    "a layer in a layer": (f"@layer a {{ @layer b {{ :root {{ {ON}: {B} }} }} :root {{ {ON}: {A} }} }}", EVERY),
    "a variable of the app": (f":root {{ --own: {A}; {ON}: var(--own) }}", EVERY),
    "a fallback": (f":root {{ --own: {A}; {ON}: var(--none, var(--own)) }}", EVERY),
    "a comment and a string": (f"/* }} */ :root {{ --own: '}}'; {ON}: {A} }}", EVERY),
}


@pytest.mark.parametrize("name", CASES)
def test_the_value_is_the_value_that_chromium_computes(name: str, fixtures: Path) -> None:
    css, wanted = CASES[name]
    styles = Styles(fixtures)
    theme = load(fixtures / "node_modules/@odere-pro/ui-components-kit-svelte/dist/facts/theme.json")
    styles.add(theme.css(), "theme.json")
    styles.add(css, "app.css")
    cascade = Cascade(styles, [ON])
    assert [cascade.value(ON, state).text for state in STATES] == wanted
    assert cascade.unread == []
