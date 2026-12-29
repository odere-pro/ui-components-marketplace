---
description: "Open items of ui_astro."
tags: [todo, ui_astro]
timestamp: 2026-12-23T12:00:00Z
---

# TODO: ui_astro

**Bottom line:** 14 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| `AK-10` reads 1 file and a selector of 1 class | The grid can be in the layout and the table in the page. It must follow each slot | owner |
| `theme` does not compute `lab()` and `color-mix()` | It reports them as `TH-02`. The conversion needs its own test values | owner |
| `audit` does not read a style with `lang`, such as SCSS | A parser for each language needs a package, and plugin code uses the standard library only | owner |
| `audit` does not follow an index file or an alias other than `@/` and `~/` | It needs the settings of the app and a reader for each form. The skill asks the model until then | owner |
| `theme` does not judge `prefers-contrast` and `min-width` | It reports them as `TH-03`. Each one doubles the states of the table | owner |
| No gate builds `shop-clean` with the packages from npm | The packages are on npm since version 0.4.0, but a build in the gate needs Node.js and the network | owner |
| No gate says that the fixture facts are old | A gate would make each change of a component change the plugin too | owner |
| No rule finds content for a slot that the component does not have | Astro drops it with no error. The catalog does not read the table "Slots" yet | owner |
| No rule finds a component that the app imports from the root of the package | The packages of Svelte and React have such a rule. The form of the root import in Astro needs a test first | owner |
| A `.scss` file of its own passes `audit` in silence | Only a `<style lang>` block gets the line `not read`. The file needs the same line, and the app can have many | owner |
| `site-parts.md` of `astro-docs` holds the parts and the checks of a docs site | They belong in a pattern `live-docs` of the package, which does not exist yet | owner |
| No skill makes a docs site with Svelte or React | Add `svelte-docs` or `react-docs` when a user asks for it | owner |
| `docs check` proves 8 of the 40 checks | The others need a browser or a running service | owner |
| 7 eval cases of versions 1.0.1 and 1.0.2 did not run. `docs/astro-evals.md` names them | The runs reached the limit of 5 USD | owner |
