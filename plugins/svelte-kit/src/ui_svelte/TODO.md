---
description: "Open items of ui_svelte."
tags: [todo, ui_svelte]
timestamp: 2026-12-25T13:30:00Z
---

# TODO: ui_svelte

**Bottom line:** 9 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| `SV-10` reads 1 file and a selector of 1 class | The grid can be in the layout and the table in the page. It must follow each `{@render}` | owner |
| `theme` does not compute `oklch()`, `lab()` and `color-mix()` | It reports them as `TH-02`. The conversion needs its own test values | owner |
| `audit` does not read a style with `lang`, such as SCSS | A parser for each language needs a package, and plugin code uses the standard library only | owner |
| `audit` counts the `h1` and the `seal` in 1 file, not in the layout and the page together | It must follow each layout. The skill asks the model until then | owner |
| `theme` does not judge `prefers-contrast` and `min-width` | It reports them as `TH-03`. Each one doubles the states of the table | owner |
| No rule finds a form with no `{#key}` in a route with a parameter | An old value in a field can be the intent. The skill asks the model until then | owner |
| No gate builds `shop-clean` with the real packages | The packages are on npm since version 0.4.0, but a build in the gate needs Node.js and the network | owner |
| The fixture facts are of version 0.4.0 | Run `make facts` after the first release, and read each test that changes | owner |
| No eval case has run with a model | A run costs money, so the owner says yes first | owner |
