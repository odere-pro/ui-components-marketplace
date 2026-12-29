---
description: "The codes of the command and the questions for the model, for the skill react-review."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# The codes and the questions

Bottom line: the command finds the first table. You answer the second table with evidence from the page.

## The codes of the command `audit`

| Code | What it finds | Effect on the user |
|---|---|---|
| `RK-01` | Plain HTML where the installed version has a component | A control with another look and no keyboard help |
| `RK-02` | A fixed colour | A text that is not readable in 1 of the modes |
| `RK-03` | A fixed space, corner or type size | A page that does not follow the theme |
| `RK-04` | A `ui-` class in a style or in the markup | A page that breaks with a new version |
| `RK-05` | A heading level that skips, or a second `h1` | A screen reader user gets a wrong outline |
| `RK-06` | A field with no label, or an image with no `alt` | A screen reader user does not know the field |
| `RK-07` | A second `seal` in 1 view, with its parts | The user does not see the main action |
| `RK-08` | A prop, a value or a component that the installed version does not know. For a removed prop, the finding names the replacement | An empty page, or a prop with no effect |
| `RK-09` | An import of an `@odere-pro` package that `package.json` does not name | A build that stops on a different machine |
| `RK-10` | A grid that grows with a table inside one of its items | A page that scrolls sideways on a phone |
| `RK-11` | A FilterBar whose `table`, `list` or `searchField` is the `id` of no element in the app. Also a FilterBar with no target, or with 2 | A filter that does not show or a search that does nothing, with no error. With no target or 2, the page stops |
| `RK-12` | A `slot` attribute in a component, or content for a place that the component does not know | A text or a button in the wrong place, or not on the page |
| `RK-13` | A listener with wrong capitals or in a form of another framework, and a form value that the state does not get | A button that does nothing, or a value that never changes |
| `RK-14` | A variable in braces in a quoted text | The user reads `{order}` and not the order |

## The questions for you

| Question | Evidence to collect |
|---|---|
| Does a part that `audit` does not follow have an `h1` or a `seal`? | A view that a router or a variable picks, a file with 2 components, and an import with a name in braces or an alias other than `@/` and `~/` |
| Is each component the right one for its need? | The heading "Use something else when" of its facts file |
| Does each part get what it needs? | The headings "Needs" and "Mistakes" of its facts file. An example is a text that must always show, in a column that the user can hide |
| Is a plain `ul` or `ol` a list of short texts? | The facts file of the list component. A list of links or cards stays plain |
| Can the user send each form with Enter, and does a file reach the server? | A Button with `submit` or a submit button in the form, and the heading "Needs" of the file component |
| Does the form keep the text of the user after an error? | The `defaultValue` or the state of each control in a form with an `action` |
| Does each event that a component sends have a listener? | The table "Events", and the `on` props of the page |
| Does a value of the last record stay after a change? | A `useState(…)` that copies a prop, and a form with no `key` |
| Does each list have a `key` from its data? | Each `map` of the page |
| Does the page show no data and an error? | The conditions in the `return` of the page |
| Does each label name the action? | "Delete the order", not "Yes" or "OK" |
| Is a colour the only sign of a state? | The text beside each colour mark |
| Is the language of each label the language of the page? | The `lang` value and the texts |
| Does a style of the page change the inside of a component? | A `:global` selector or a `data-part` in a style |
| Does a text of a user go through `dangerouslySetInnerHTML`? | Each use of it, and where its value comes from |
