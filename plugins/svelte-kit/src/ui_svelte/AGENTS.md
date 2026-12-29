---
description: "Checks of a Svelte or SvelteKit app that uses the @odere-pro components: the commands facts, audit and theme."
tags: [agents, ui_svelte]
timestamp: 2026-12-25T13:30:00Z
---

# ui_svelte

**Bottom line:** This package has three commands: `facts`, `audit` and `theme`. Each one reads files only, prints plain text and exits 0 on pass, 1 on a finding and 2 on bad input.

## Why

The facts of a component live in its npm package, because each app can have another version. The code holds no list of props. It reads them from the installed facts and compares the app with them.

## How

| File | What it holds |
|---|---|
| `files.py` | `tree`: the files of the app without build folders and packages. `read`, `Lines`, `Place`, and `BadInput` for exit 2 |
| `packages.py` | `find`, `copies`, `mismatches` and `facts_folder`: the packages as Node.js resolves them, from the app folder up, and through the links of pnpm |
| `scan.py` | `close` and `blank`: the end of a string, a template, a comment or a bracket in script code |
| `markup.py` | `page`: the tags, the snippets and the code of a `.svelte` or `.html` file. Each tag has its attributes, classes, parents and block |
| `imports.py` | The imports of a script, a style and a page, and the local name of each component |
| `css.py` | `sheet`: the declarations of a CSS text, each with its selectors, conditions and layer |
| `colour_names.py` | The 148 colour names of CSS |
| `colour.py` | `parse`, `over`, `contrast` and `shown`. `shown` cuts to 2 decimals, so 4.499 does not show as 4.50 |
| `oklch.py` | `srgb`: the sRGB channels of an `oklch()` colour, or `None` when the colour is outside sRGB. `theme` then gives `TH-02`, because each screen shows such a colour differently |
| `states.py` | The 6 states of a page: the system in dark or light, and `data-mode` under each one. A rule gives yes, no or not known |
| `cascade.py` | `Styles` and `Cascade`: the value of a variable in 1 state, by importance, layer, weight and order |
| `theme_data.py` | `load`: the variables, the pairs and the needed ratios of `theme.json` |
| `theme.py` | The command `theme`, with the codes `TH-01` to `TH-06` |
| `catalog.py` | `catalog`: the components of the installed facts, with their props, values, snippets, events and heading level |
| `app.py` | `load` and `pages`: the files of the app with their imports, the document of the app, and the script of the mode |
| `facts.py` | The command `facts` |
| `served.py` | `served`: the scripts in `public` and `static`, which the app serves as files. `facts` looks there for the 2 scripts of the `head` |
| `rule.py` | `Finding` and `at` |
| `rules_markup.py` | The rules `SV-01` and `SV-04` to `SV-08` for the markup |
| `rules_style.py` | The rules `SV-02`, `SV-03`, `SV-04` and `SV-10` for the styles |
| `rules_svelte.py` | The rules `SV-12`, `SV-13` and `SV-14`: what Svelte drops with no error, or stops at only when the page runs |
| `rules_app.py` | The rule `SV-11`: a FilterBar whose table, list or search field is not in the app, or that has no target or 2. It reads each page, also with `--file`. An `id` from code can be any of them, so the rule then finds nothing for that kind |
| `rules_page.py` | `second_marks`: the rules `SV-05` and `SV-07` for a page together with its layouts and its parts. It follows each `+layout.svelte` above the page, with groups and the `@` reset, and each local import that a file uses as a tag. A tag in a branch or in the content of a `slot` does not count. A second mark in the same file is the work of `rules_markup.py` |
| `rules_package.py` | The rule `SV-09`: an import of a package that the nearest `package.json` does not name |
| `audit.py` | The command `audit` |

- **Requirements:** `SS-01` facts, `SS-02` audit, `SS-03` theme, `SS-04` text readers, `SS-05` colours, `SS-06` cascade, `SS-07` the rules for Svelte, `SS-10` the examples of the skills.
- **Twin modules:** 14 modules are the same as in the Astro and React plugins, except for the names. The list `TWINS` in `tests/test_marketplace.py` names them, and a test compares them. A second test compares the tables of `rules_markup.py` for plain HTML. Change all 3 copies in 1 change.
- **No facts:** the commands `audit` and `facts` exit 1. Nothing was checked, so it is not a pass.
- **Not read:** a `<style lang="scss">` block gets a line `not read` and exit 1.
- **Not known is not a pass:** `theme` prints `?` for a ratio that it cannot compute, and a finding with the reason.
- **Sizes:** `TH-03` is only for a colour that a mode sets or a pair reads. A size on 1 part of the page, such as `--ui-width-text`, changes no ratio.
- **Two light modes:** the table of `theme` has 4 columns. `TH-05` compares all 6 states.
- **The document:** `src/app.html` of SvelteKit or `index.html` of Vite. A `data-mode` with a place such as `%mode%` is not fixed, because a hook writes it.
- **The theme and the layouts:** 2 root layouts can each import the theme, because a page has only 1 of them. A second import below a layout with the theme is a finding.
- **The script of the mode:** it counts in `<svelte:head>`, in a hook with `transformPageChunk`, and as a script of the document.
- **A snippet is no condition:** `{#if}`, `{#each}`, `{#key}` and `{#await}` give a tag a block, and `{#snippet}` does not. So 2 seals in 2 snippets are a finding.
- **A binding that the library allows:** `SV-13` finds a `bind:` only when the facts of that prop do not name it. If another prop of the part takes a `bind:`, the finding names it.
- **A quoted place:** `SV-14` finds `{word}` when the facts of the prop name that place, or when the file does not name the word.
- **Plain HTML that is not a finding:** a `ul` or an `ol`, because it can hold links or cards. A `fieldset`, because an Option needs one. A `button` with `hidden`, because Enter sends a form of 2 or more text fields only when the form has a submit button.
- **Roles and navigations:** `ROLES` in `rules_markup.py` names the component for a role. `NAVS` names it for a `nav` whose label has the word "breadcrumb" or "pagination". A `separator` that takes the focus is a control and not a line, so it gives no finding. A `separator` on an `li` is a line of a menu, so it gives none.
- **Parts of 1 component:** `SV-01` gives 1 finding for a `tablist` and none for its tabs. A `kbd` that holds more `kbd` elements also gives 1 finding. If the facts have no Tabs, a `button` with the role `tab` gets the Button.
- **Older facts:** a rule offers only a component that the installed facts name. If the Field has the prop `options`, a plain `select` gets the Field.
- **A prop in lower case:** `SV-08` reports it when a different component has the prop. `NATIVE` in `rules_markup.py` holds the HTML attributes that are always correct.
- **A removed prop:** the facts give it the type `Removed`, with no code marks. `catalog.py` keeps it in `removed` and not in `props`, so no rule reads it as a valid prop. `SV-08` gives the text of the last column, which names the replacement. `SV-13` then gives no second finding. A snippet with the name of a removed prop gets `SV-12`.
- **Two scripts in the `head`:** `mode.prePaint` and `sideColumns.prePaint` have the same second word. `app.py` tells them apart. `facts` asks for the second one when a component has `sideControls`.
- **The fixture facts:** `make facts` copies them from the built `packages/svelte`. Do not change them by hand.
- **Examples of the facts:** `audit` gives no finding for the example of each component and each pattern. A test runs all of them.
- **Browser proof:** on 2026-12-25, a built SvelteKit app with 18 pages in Chromium gave each result behind `SV-08`, `SV-10`, `SV-12`, `SV-13` and `SV-14`.
- **Grid proof:** the same app at 390 px was 522 px wide with no column, 522 px with `1fr` and 379 px with `minmax(0, 1fr)`.

### Add an audit rule

1. Add a function to a `rules_*.py` module, and add it to `RULES`.
2. Add a hit and a near miss to the tables in `test_ui_audit.py` or `test_ui_rules_svelte.py`.
3. Add the code to `skills/svelte-review/references/questions.md`.
