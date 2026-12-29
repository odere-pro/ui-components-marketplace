---
description: "From each symptom to its causes, for the skill svelte-debug."
tags: [reference, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# From the symptom to the cause

Bottom line: find the symptom, do the checks from top to bottom, and stop at the first one that is true.

## A part does not show

| Check | Fix |
|---|---|
| `audit` prints `SV-12` | Use `{#snippet name()}`, with a name of the table "Slots" |
| `audit` prints `SV-11` | Give the table, the list or the search field the `id` that the finding names. With no target, give the FilterBar `table` or `list` |
| The FilterBar has a `list`, and it does not show | Put `data-values` on each child of the list, not on the card in it |
| The facts file of the part has the word "hidden" under "Mistakes" | Do what that line says. The part hides itself, and no error shows |
| The part gets an empty list | Correct the data, or show the empty state |
| The part is a layer, such as a Dialog or a Popover | Read its heading "Needs". A control must open it |
| The part is in a column on the right, and the screen is below 1266 px | The layout can show that column on a wide screen only. Give the content the second place that its facts name |
| The part is in a side column that the user collapsed | The browser keeps that choice. Open the column with its button |
| A search has no button | Give it the opener that its heading "Needs" names |
| The note of a table row does not open | Write the 2 texts for a screen reader that the facts of the table name. Without them, no row opens |
| The console of the browser has an error of a script | Correct that error first. A part can wait for its script |

## A component has no style

| Check | Fix |
|---|---|
| `facts` prints `theme: 0 imports` and `theme from a layout component: none` | Import the theme 1 time in the root layout |
| The page is in a group with another root layout, such as `(print)/+layout.svelte` | Import the theme in that root layout too |
| A class of the page style is on the component | Read "The style of a class" in references/syntax.md of the skill `svelte-build` |
| `facts` prints a mismatch | Install all `@odere-pro` packages again in 1 command |
| A style of the app with no layer changes the same element | Remove it, or change a `--ui-` variable |

## The mode is wrong

| Check | Fix |
|---|---|
| The `html` element has a fixed `data-mode` and the app has a switch | Remove the `data-mode` |
| The browser holds a saved mode from an earlier test | Remove the value from the storage of the page, and load it again |
| Only some parts are wrong: a style has a fixed colour | Run `audit`, and correct each `SV-02` |
| The light colours are in 1 of the 2 light blocks only | Run the skill `svelte-theme` |

## The page flashes in the wrong mode

| Check | Fix |
|---|---|
| `facts` prints `pre-paint script no` | Add the script of `ModeSwitch.md` to the `head` |
| The page has `ssr = false`, and the script is in `<svelte:head>` | Write it in `src/hooks.server.ts`. The skill `svelte-setup` has the code |
| The script is in the `body` or after a style sheet that loads slowly | Move it to the `head` |

## The side columns change their width after each load

| Check | Fix |
|---|---|
| `facts` prints `no file has the script sideColumns.prePaint` | Add the script to the `head`, as the heading "Needs" of the layout says |

## Something changed after an upgrade

| Check | Fix |
|---|---|
| The build stops, and `audit` prints `SV-08` | Use the replacement that the finding names, and give each prop that is missing |
| The type check finds no such export in `@odere-pro/ui-components-kit-core` | Read the changelog of that package. No command of this plugin finds it |
| The lines of text are wider | Set the width of the text as the facts of the layout say |
| A test does not find a control | The control can have a new name. Read the headings "Props" and "Accessibility" of its facts file |
| A part looks different, and no check has a finding | Compare the old and the new `theme.md`. A new look is not a fault, so ask the owner |

## The page answers with error 500, or the build stops at a page

| Check | Fix |
|---|---|
| The log has a `ReferenceError`, and the name stands in braces in a quoted text | `audit` prints `SV-14`. Write the text as `{'…'}` |
| The message names a prop with an empty or a wrong value | Read the table "Props" and the heading "Mistakes" of that component |
| The value comes from data | Correct the data, or show the empty state |
| The prop is from another version | Run `facts`, and use the props of the installed version |
| The build is green, and the page still fails | The build does not check a prop. Run `svelte-check` |

## A component ignores a prop

| Check | Fix |
|---|---|
| `audit` prints `SV-08` for the prop | The installed version has no such prop. If the finding names a replacement, use it. If not, search the facts for the component that has the prop now |
| The prop is a native attribute, and the root of the component is not the control | Read the heading "Mistakes" of that component |

## The page scrolls sideways on a phone

| Check | Fix |
|---|---|
| `audit` prints `SV-10` | Set `grid-template-columns: minmax(0, 1fr)` on that grid |
| A grid of the layout holds `{@render children()}` with the table | Set the same column on the grid of the layout |
| An element is wider than the page: compare each `getBoundingClientRect().right` with `innerWidth` | Remove its fixed width, or let the text wrap |

## The build does not find a package

| Check | Fix |
|---|---|
| `audit` prints `SV-09` | Add the package to `package.json`. A strict package manager hides a package that only a component needs |
| The package is in `package.json`, but not in `node_modules` | Run the install command of the package manager |

## An event does not arrive

| Check | Fix |
|---|---|
| `audit` prints `SV-13` | Write `on` and the exact name of the table "Events", such as `onconfirm` |
| The name is not in the table "Events" of the facts file | Use the name of the table |
| The event is `toggle` of a Disclosure, and the listener is on a parent | `toggle` does not bubble. Listen on the Disclosure |
| The Dialog closes before the check of the server ends | Call `event.preventDefault()` before the first `await` |
| Another listener stops the event | Search the app for `stopPropagation` |
| A Button does not send its form | Write the prop `submit`, if the facts of the Button name it. If they do not, call `form.requestSubmit()` when the user presses it |
| A Button stays on its words for the wait and ignores each press | Set `sending` to `false` when the answer comes, also after an error |
| Enter does not send a form of 2 or more text fields | Write the prop `submit` on the Button, if its facts name it. If they do not, add `<button type="submit" hidden>Save</button>` to the form, with the text of the Button |
| The server gets the name of a file and no content | Read the heading "Needs" of the file component |

## A variable does not follow a field

| Check | Fix |
|---|---|
| The part has a prop with no `bind:`, such as `value={name}` | Write `bind:value={name}`, if the facts file names it. With no `bind:`, the prop is only the first value |
| `audit` prints `SV-13` for a `bind:` | Write the `bind:` that the finding names. If it names none, read the value with `new FormData(form)`, or in `oninput` |

## A part shows the data of the last page

| Check | Fix |
|---|---|
| A `$state(…)` reads `params` or `data` | Use `$derived`. SvelteKit keeps the component when only the parameter of the route changes |
| A form part keeps the text of the last record | Put the form in `{#key}` with the `id` of the record |
| `onMount` does the work of 1 record | Use `$effect`, or do it in the `load` function |
| The page is right, and a page with that part alone shows the fault too | It is a fault of the library. Report the version and the page |
