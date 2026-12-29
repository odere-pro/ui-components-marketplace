---
description: "The codes of the command and the questions for the model, for the skill svelte-review."
tags: [reference, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# The codes and the questions

Bottom line: the command finds the first table. You answer the second table with evidence from the page.

## The codes of the command `audit`

| Code | What it finds | Effect on the user |
|---|---|---|
| `SV-01` | Plain HTML where the installed version has a component | A control with another look and no keyboard help |
| `SV-02` | A fixed colour | A text that is not readable in 1 of the modes |
| `SV-03` | A fixed space, corner or type size | A page that does not follow the theme |
| `SV-04` | A `ui-` class in a style or in the markup | A page that breaks with a new version |
| `SV-05` | A heading level that skips, or a second `h1` | A screen reader user gets a wrong outline |
| `SV-06` | A field with no label, or an image with no `alt` | A screen reader user does not know the field |
| `SV-07` | A second `seal` in 1 page, with its layouts and its parts | The user does not see the main action |
| `SV-08` | A prop, a value or a component that the installed version does not know. For a removed prop, the finding names the replacement | A page that answers with error 500, or a prop with no effect |
| `SV-09` | An import of an `@odere-pro` package that `package.json` does not name | A build that stops on a different machine |
| `SV-10` | A grid that grows with a table inside one of its items | A page that scrolls sideways on a phone |
| `SV-11` | A FilterBar whose `table`, `list` or `searchField` is the `id` of no element in the app. Also a FilterBar with no target, or with 2 | A filter that does not show or a search that does nothing, with no error. With no target or 2, the page stops |
| `SV-12` | A `slot` attribute in a component, or a snippet that the component does not know | A text or a button that does not show, with no error |
| `SV-13` | A listener in the old form or with wrong capitals, and a `bind:` that a part does not have | A button that does nothing, or a value that never changes |
| `SV-14` | A place such as `{total}` in a quoted text | A page that answers with error 500 |

## The questions for you

| Question | Evidence to collect |
|---|---|
| Does a part that `audit` does not follow have an `h1` or a `seal`? | Each part from a package, an index file or an alias other than `$lib/` |
| Is each component the right one for its need? | The heading "Use something else when" of its facts file |
| Does each part get what it needs? | The headings "Needs" and "Mistakes" of its facts file. An example is a text that must always show, in a column that the user can hide |
| Is a plain `ul` or `ol` a list of short texts? | The facts file of the list component. A list of links or cards stays plain |
| Can the user send each form with Enter, and does a file reach the server? | A Button with `submit` or a submit button in the form, and the heading "Needs" of the file component |
| Does each event that a component sends have a listener? | The table "Events", and the `on` props of the page |
| Does a value of the last page stay after a link? | A `$state(…)` that reads `params` or `data` in a route with a parameter |
| Does the page show no data and an error? | The `{#if}` blocks of the page |
| Does each label name the action? | "Delete the order", not "Yes" or "OK" |
| Is a colour the only sign of a state? | The text beside each colour mark |
| Is the language of each label the language of the page? | The `lang` value and the texts |
| Does a style of the page change the inside of a component? | A `:global` selector or a `data-part` in a style |
| Does a text of a user go through `{@html}`? | Each `{@html}`, and where its value comes from |
