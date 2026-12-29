---
description: "Checks of an Astro app that uses the @odere-pro components: the commands facts, audit, theme and docs."
tags: [agents, ui_astro]
timestamp: 2026-12-23T12:00:00Z
---

# ui_astro

**Bottom line:** This package has 4 commands: `facts`, `audit`, `theme` and `docs`. Each one reads files only, prints plain text and exits 0 on pass, 1 on a finding and 2 on bad input.

## Why

The facts of a component live in its npm package, because each app can have another version. The code holds no list of props. It reads them from the installed facts and compares the app with them.

## How

| File | What it holds |
|---|---|
| `files.py` | `tree`: the files of the app without build folders and packages. `read`, `Lines`, `Place`, and `BadInput` for exit 2 |
| `packages.py` | `find`, `copies`, `mismatches` and `facts_folder`: the packages as Node.js resolves them, from the app folder up, and through the links of pnpm |
| `scan.py` | `close` and `blank`: the end of a string, a template, a comment or a bracket in script code |
| `markup.py` | `page`: the front matter and the tags of an `.astro` file, each with its attributes, parents and expression branch |
| `imports.py` | The imports of a script, a style and a page, and the local name of each component |
| `css.py` | `sheet`: the declarations of a CSS text, each with its selectors, conditions and layer |
| `colour_names.py` | The 148 colour names of CSS |
| `colour.py` | `parse`, `over`, `contrast` and `shown`. `shown` cuts to 2 decimals, so 4.499 does not show as 4.50 |
| `oklch.py` | `srgb`: the sRGB channels of an `oklch()` colour, or `None` when the colour is outside sRGB. `theme` then gives `TH-02`, because each screen shows such a colour differently |
| `states.py` | The 6 states of a page: the system in dark or light, and `data-mode` under each one. A rule gives yes, no or not known |
| `cascade.py` | `Styles` and `Cascade`: the value of a variable in 1 state, by importance, layer, weight and order |
| `theme_data.py` | `load`: the variables, the pairs and the needed ratios of `theme.json` |
| `theme.py` | The command `theme`, with the codes `TH-01` to `TH-06` |
| `catalog.py` | `catalog`: the components of the installed facts, with their props, values and heading level |
| `app.py` | `load` and `pages`: the files of the app with their imports, and the `html` elements |
| `facts.py` | The command `facts` |
| `served.py` | `served`: the scripts in `public` and `static`, which the app serves as files. `facts` looks there for the 2 scripts of the `head` |
| `rule.py` | `Finding` and `at` |
| `rules_markup.py` | The rules `AK-01` and `AK-04` to `AK-08` for the markup |
| `rules_style.py` | The rules `AK-02`, `AK-03`, `AK-04` and `AK-10` for the styles |
| `rules_app.py` | The rule `AK-11`: a FilterBar whose table, list or search field is not in the app, or that has no target or 2. It reads each page, also with `--file`. An `id` from code can be any of them, so the rule then finds nothing for that kind |
| `rules_page.py` | `second_marks`: the rules `AK-05` and `AK-07` for a page together with its layout and its parts. It follows each local import that the page uses as a tag. A tag in a branch or in the content of a `slot` does not count. A second mark in the same file is the work of `rules_markup.py` |
| `rules_package.py` | The rule `AK-09`: an import of a package that the nearest `package.json` does not name |
| `audit.py` | The command `audit` |
| `docs.py` | The command `docs`: `sources` lists the sources of facts of a project, and `check` checks a built docs site |
| `docs_sources.py` | `sources`: the tasks, the commands, the API schema, the results, the tests and the documents, each with its count |
| `docs_site.py` | `load`: the built pages as nodes with their attributes, text and line |
| `docs_rules.py` | The checks `LD-1`, `LD-16`, `LD-18` and `LD-33` for 1 page, and `LD-33` for the styles |
| `docs_links.py` | The checks `LD-29` for the links and `LD-34` for the size of the scripts |
| `docs_facts.py` | The checks `LD-28` against `results.json` and `LD-30` against the commit in `.git` |

- **Requirements:** `AS-01` facts, `AS-02` audit, `AS-03` theme, `AS-04` text readers, `AS-05` colours, `AS-06` cascade, `AS-10` the examples of the skills, `AS-11` docs.
- **Twin modules:** 14 modules are the same as in the Svelte and React plugins, except for the names. The list `TWINS` in `tests/test_marketplace.py` names them, and a test compares them. A second test compares the tables of `rules_markup.py` for plain HTML. Change all 3 copies in 1 change.
- **No facts:** the commands `audit` and `facts` exit 1. Nothing was checked, so it is not a pass.
- **Not checked:** `docs check` names `LD-28` with no `--data` and `LD-30` with no `--root`. If the option is given and the check cannot run, the exit code is 1.
- **Results:** `LD-28` reads the value next to the name: the first `dd`, the cells of the same row or the next element. It accepts a rounded number, a share as a percentage and a separator in the thousands.
- **Paths:** `LD-29` compares the case of each letter, because GitHub Pages does. A file system on macOS does not.
- **Size of the scripts:** `LD-34` follows the static imports and the scripts of an `astro-island`. It does not count a script that `import()` loads later.
- **Not read:** a `<style lang="scss">` block gets a line `not read` and exit 1.
- **Not known is not a pass:** `theme` prints `?` for a ratio that it cannot compute, and a finding with the reason.
- **Sizes:** `TH-03` is only for a colour that a mode sets or a pair reads. A size on 1 part of the page, such as `--ui-width-text`, changes no ratio.
- **Two light modes:** the table of `theme` has 4 columns. `TH-05` compares all 6 states.
- **Plain HTML that is not a finding:** a `ul` or an `ol`, because it can hold links or cards. A `fieldset`, because an Option needs one. A `button` with `hidden`, because Enter sends a form of 2 or more text fields only when the form has a submit button. Chromium and WebKit gave this result.
- **Roles and navigations:** `ROLES` in `rules_markup.py` names the component for a role. `NAVS` names it for a `nav` whose label has the word "breadcrumb" or "pagination". A `separator` that takes the focus is a control and not a line, so it gives no finding. A `separator` on an `li` is a line of a menu, so it gives none.
- **Parts of 1 component:** `AK-01` gives 1 finding for a `tablist` and none for its tabs. A `kbd` that holds more `kbd` elements also gives 1 finding. If the facts have no Tabs, a `button` with the role `tab` gets the Button.
- **Older facts:** a rule offers only a component that the installed facts name. If the Field has the prop `options`, a plain `select` gets the Field.
- **A prop in lower case:** `AK-08` reports it when a different component has the prop. `NATIVE` in `rules_markup.py` holds the HTML attributes that are always correct.
- **A removed prop:** the facts give it the type `Removed`, with no code marks. `catalog.py` keeps it in `removed` and not in `props`, so no rule reads it as a valid prop. `AK-08` gives the text of the last column, which names the replacement.
- **Two scripts in the `head`:** `mode.prePaint` and `sideColumns.prePaint` have the same second word. `app.py` tells them apart. `facts` asks for the second one when a component has `sideControls`.
- **The fixture facts:** `make facts` copies them from the built `packages/astro`. Do not change them by hand.
- **Mismatch:** a version outside the range that the app or a package declares, or 2 versions of 1 package. The packages of 1 release have the same version.
- **Examples of the facts:** `audit` gives no finding for the example of each component and each pattern. A test runs all of them.
- **Browser proof:** Chromium 161 gave the same value for the 29 cases of `test_ui_cascade.py`.
- **Grid proof:** 12 pages at 390 px gave the rule `AK-10`. A table inside an item of a grid made the page 805 px wide with no column and 820 px with `1fr`. A table that is a direct item, or a column of `minmax(0, 1fr)`, gave 379 px.

### Add an audit rule

1. Add a function to a `rules_*.py` module, and add it to `RULES`. `rules_page.py` has no `RULES`: `audit.py` calls it.
2. Add a hit and a near miss to the tables in `test_ui_audit.py`.
3. Add the code to `skills/astro-check/references/questions.md`.
