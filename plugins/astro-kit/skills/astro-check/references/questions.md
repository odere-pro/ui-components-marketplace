---
description: "The codes of the command and the questions for the model, for the skill astro-check."
tags: [reference, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# The codes and the questions

Bottom line: the command finds the first table. You answer the second table with evidence from the page.

## The codes of the command `audit`

| Code | What it finds | Effect on the user |
|---|---|---|
| `AK-01` | Plain HTML where the installed version has a component | A control with another look and no keyboard help |
| `AK-02` | A fixed colour | A text that is not readable in 1 of the modes |
| `AK-03` | A fixed space, corner or type size | A page that does not follow the theme |
| `AK-04` | A `ui-` class in a style or in the markup | A page that breaks with a new version |
| `AK-05` | A heading level that skips, or a second `h1` | A screen reader user gets a wrong outline |
| `AK-06` | A field with no label, or an image with no `alt` | A screen reader user does not know the field |
| `AK-07` | A second `seal` in 1 page, with its layout and its parts | The user does not see the main action |
| `AK-08` | A prop or a component that the installed version does not know, such as a prop that moved to another component. For a removed prop, the finding names the replacement | A build that stops, or a prop with no effect |
| `AK-09` | An import of an `@odere-pro` package that `package.json` does not name | A build that stops on a different machine |
| `AK-10` | A grid that grows with a table inside one of its items | A page that scrolls sideways on a phone |
| `AK-11` | A FilterBar whose `table`, `list` or `searchField` is the `id` of no element in the app. Also a FilterBar with no target, or with 2 | A filter that does not show or a search that does nothing, with no error. With no target or 2, the page stops |

## The questions for you

| Question | Evidence to collect |
|---|---|
| Does a part that `audit` does not follow have an `h1` or a `seal`? | Each part from a package, an index file or an alias other than `@/` and `~/` |
| Is each component the right one for its need? | The heading "Use something else when" of its facts file |
| Does each part get what it needs? | The headings "Needs" and "Mistakes" of its facts file. An example is a text that must always show, in a column that the user can hide |
| Is a plain `ul` or `ol` a list of short texts? | The facts file of the list component. A list of links or cards stays plain |
| Can the user send each form with Enter, and does a file reach the server? | A Button with `submit` or a submit button in the form, and the heading "Needs" of the file component |
| Does each event that a component sends have a listener? | The table "Events", and the scripts of the page |
| Does the page show no data and an error? | The branches of the page |
| Does each label name the action? | "Delete the order", not "Yes" or "OK" |
| Is a colour the only sign of a state? | The text beside each colour mark |
| Is the language of each label the language of the page? | The `lang` value and the texts |
| Does a style of the page change the inside of a component? | A `:global` selector or a `data-part` in a style |
