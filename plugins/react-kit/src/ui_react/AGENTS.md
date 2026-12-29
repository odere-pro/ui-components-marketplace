---
description: "Checks of a React app that uses the @odere-pro components: the commands facts, audit and theme."
tags: [agents, ui_react]
timestamp: 2026-12-27T17:30:00Z
---

# ui_react

**Bottom line:** This package has three commands: `facts`, `audit` and `theme`. Each one reads files only, prints plain text and exits 0 on pass, 1 on a finding and 2 on bad input.

## Why

The facts of a component live in its npm package, because each app can have another version. The code holds no list of props. It reads them from the installed facts and compares the app with them.

## How

| File | What it holds |
|---|---|
| `files.py` | `tree`: the files of the app without build folders and packages. `read`, `Lines`, `Place`, and `BadInput` for exit 2 |
| `packages.py` | `find`, `copies`, `mismatches` and `facts_folder`: the packages as Node.js resolves them, from the app folder up, and through the links of pnpm |
| `scan.py` | `close` and `blank`: the end of a string, a template, a comment or a bracket in script code |
| `markup.py` | `page`: the tags, the attributes and the code of a `.tsx` or `.jsx` file. Each tag has its parents, its `return`, its conditions and the prop that holds it |
| `document.py` | `document`: the tags of `index.html` |
| `inline.py` | `inline`: the prop `style` of an element as CSS text |
| `imports.py` | The imports of a script, a style and a page, and the local name of each component |
| `css.py` | `sheet`: the declarations of a CSS text, each with its selectors, conditions and layer |
| `colour_names.py` | The 148 colour names of CSS |
| `colour.py` | `parse`, `over`, `contrast` and `shown`. `shown` cuts to 2 decimals, so 4.499 does not show as 4.50 |
| `oklch.py` | `srgb`: the sRGB channels of an `oklch()` colour, or `None` when the colour is outside sRGB. `theme` then gives `TH-02`, because each screen shows such a colour differently |
| `states.py` | The 6 states of a page: the system in dark or light, and `data-mode` under each one. A rule gives yes, no or not known |
| `cascade.py` | `Styles` and `Cascade`: the value of a variable in 1 state, by importance, layer, weight and order |
| `theme_data.py` | `load`: the variables, the pairs and the needed ratios of `theme.json` |
| `theme.py` | The command `theme`, with the codes `TH-01` to `TH-06` |
| `catalog.py` | `catalog`: the components of the installed facts, with their props, values, places for content, events, form values and heading level |
| `app.py` | `load` and `pages`: the files of the app with their imports, the document of the app, the server render and the script of the mode |
| `facts.py` | The command `facts` |
| `served.py` | `served`: the scripts in `public` and `static`, which the app serves as files. `facts` looks there for the 2 scripts of the `head` |
| `rule.py` | `Finding` and `at` |
| `rules_markup.py` | The rules `RK-01` and `RK-04` to `RK-08` for the markup |
| `rules_style.py` | The rules `RK-02`, `RK-03` and `RK-04` for the styles, also for the prop `style` |
| `rules_react.py` | The rules `RK-12`, `RK-13` and `RK-14`: what React drops with no error on the page |
| `rules_app.py` | The rules `RK-10` and `RK-11`: a grid that grows with a table, also when its class is in a CSS file, and a FilterBar whose table, list or search field is not in the app, or that has no target or 2. An `id` from code can be any of them, so `RK-11` then finds nothing for that kind |
| `rules_page.py` | `second_marks`: the rules `RK-05` and `RK-07` for a view together with the components that it uses. It follows a default import of a local file with 1 component. Each direct part counts 1 time, so a fault deep in the app is told in 1 place. A second mark in the same `return` is the work of `rules_markup.py` |
| `rules_package.py` | The rule `RK-09`: an import of a package that the nearest `package.json` does not name |
| `audit.py` | The command `audit` |

- **Requirements:** `RS-01` facts, `RS-02` audit, `RS-03` theme, `RS-04` text readers, `RS-05` colours, `RS-06` cascade, `RS-07` the rules for React, `RS-10` the examples of the skills.
- **Twin modules:** 14 modules are the same as in the Astro and Svelte plugins, except for the names. The list `TWINS` in `tests/test_marketplace.py` names them, and a test compares them. A second test compares the tables of `rules_markup.py` for plain HTML. Change all 3 copies in 1 change.
- **No facts:** the commands `audit` and `facts` exit 1. Nothing was checked, so it is not a pass.
- **Not read:** a `.scss`, `.sass`, `.less` or `.styl` file gets a line `not read` and exit 1.
- **Not known is not a pass:** `theme` prints `?` for a ratio that it cannot compute, and a finding with the reason.
- **Sizes:** `TH-03` is only for a colour that a mode sets or a pair reads. A size on 1 part of the page, such as `--ui-width-text`, changes no ratio.
- **Two light modes:** the table of `theme` has 4 columns. `TH-05` compares all 6 states.
- **The document:** `index.html`, or a component that draws the `html` element.
- **The script of the mode:** `facts` asks for it only when the app renders on a server. With no server, the ModeSwitch sets the mode itself, and the facts of the library say so.
- **The theme:** 2 imports are right only when each one is in the start file of a different `index.html`.
- **A `return` is a page of its own:** `RK-05` and `RK-07` count in 1 `return`, and 2 branches of a condition do not add up.
- **A state with no `onChange`:** `RK-13` reports it only for a name of `useState` in the same file. A value from a prop or a fixed value can be right.
- **A quoted place:** `RK-14` finds `{word}` when the file has a variable with that name. A place that the facts of the component name before the example is right, such as `{page}` of the Pager.
- **Plain HTML that is not a finding:** a `ul` or an `ol`, because it can hold links or cards. A `fieldset`, because an Option needs one. A `button` with `hidden`, because Enter sends a form of 2 or more text fields only when the form has a submit button.
- **Roles and navigations:** `ROLES` in `rules_markup.py` names the component for a role. `NAVS` names it for a `nav` whose label has the word "breadcrumb" or "pagination". A `separator` that takes the focus is a control and not a line, so it gives no finding. A `separator` on an `li` is a line of a menu, so it gives none.
- **Parts of 1 component:** `RK-01` gives 1 finding for a `tablist` and none for its tabs. A `kbd` that holds more `kbd` elements also gives 1 finding. If the facts have no Tabs, a `button` with the role `tab` gets the Button.
- **Older facts:** a rule offers only a component that the installed facts name. If the Field has the prop `options`, a plain `select` gets the Field.
- **A prop in lower case:** `RK-08` reports it when a different component has the prop. `NATIVE` in `rules_markup.py` holds the HTML attributes that are always correct.
- **A removed prop:** the facts give it the type `Removed`, with no code marks. `catalog.py` keeps it in `removed` and not in `props`, so no rule reads it as a valid prop. `RK-08` gives the text of the last column, which names the replacement. `RK-12` and `RK-13` then give no second finding, and `RK-13` offers no removed prop.
- **Two scripts in the `head`:** `mode.prePaint` and `sideColumns.prePaint` have the same second word. `app.py` tells them apart. `facts` asks for the second one when a component has `sideControls`, and only on a server render.
- **The fixture facts:** `make facts` copies them from the built `packages/react`. Do not change them by hand.
- **Examples of the facts:** `audit` gives no finding for the example of each component and each pattern. A test runs all of them.
- **Browser proof:** on 2026-12-27, a page in Chromium gave each result behind `RK-08` and `RK-10` to `RK-14`, with React 19.3.1. The packages came from a local build of version 0.5.0. On 2026-12-28, a page with version 0.6.0 from npm gave each result behind the FilterBar part of `RK-11`.
- **Grid proof:** the same page at 390 px was 460 px wide with no column, 460 px with `1fr` and 379 px with `minmax(0, 1fr)`.

### Add an audit rule

1. Add a function to a `rules_*.py` module, and add it to `RULES`.
2. Add a hit and a near miss to the tables in `test_ui_audit.py`, `test_ui_rules_app.py` or `test_ui_rules_react.py`.
3. Add the code to `skills/react-review/references/questions.md`.
