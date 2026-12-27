---
description: "Open items of ui_react."
tags: [todo, ui_react]
timestamp: 2026-12-27T17:30:00Z
---

# TODO: ui_react

**Bottom line:** 9 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| `RK-10` does not follow a component of the app | The grid can be in `App.tsx` and the table in the page | owner |
| `theme` does not compute `oklch()`, `lab()` and `color-mix()` | It reports them as `TH-02`. The conversion needs its own test values | owner |
| `audit` does not read SCSS, Sass, Less and Stylus | A parser for each language needs a package, and plugin code uses the standard library only | owner |
| `audit` does not read a style in a template literal, as a CSS-in-JS package writes it | Each package has its own form | owner |
| `audit` counts the `h1` and the `seal` in 1 `return`, not in the whole page | It must follow each component of the app. The skill asks the model until then | owner |
| `theme` does not judge `prefers-contrast` and `min-width` | It reports them as `TH-03`. Each one doubles the states of the table | owner |
| No rule finds a form with no `key` in a view that shows more than 1 record | An old value in a field can be the intent. The skill asks the model until then | owner |
| No gate builds `shop-clean` with the real packages | The React package is not on npm, and a build in the gate needs Node.js and the network | owner |
| No eval case has run with a model | `docs/react-evals.md` has the price. A run costs money, so the owner says yes first | owner |
