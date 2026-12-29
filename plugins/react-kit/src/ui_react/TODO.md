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
| `theme` does not compute `lab()` and `color-mix()` | It reports them as `TH-02`. The conversion needs its own test values | owner |
| `audit` does not read SCSS, Sass, Less and Stylus | A parser for each language needs a package, and plugin code uses the standard library only | owner |
| `audit` does not read a style in a template literal, as a CSS-in-JS package writes it | Each package has its own form | owner |
| `audit` does not count the `h1` and the `seal` of a view that a router picks, or of a file with 2 components | It needs a reader for each router. The skill asks the model until then | owner |
| `theme` does not judge `prefers-contrast` and `min-width` | It reports them as `TH-03`. Each one doubles the states of the table | owner |
| No rule finds a form with no `key` in a view that shows more than 1 record | An old value in a field can be the intent. The skill asks the model until then | owner |
| No gate builds `shop-clean` with the packages from npm | The React package is on npm since version 0.6.0, but a build in the gate needs Node.js and the network | owner |
| No gate says that the fixture facts are old | A gate would make each change of a component change the plugin too | owner |
