---
description: "From each symptom to its causes, for the skill react-debug."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# From the symptom to the cause

Bottom line: find the symptom, do the checks from top to bottom, and stop at the first one that is true.

## A part does not show

| Check | Fix |
|---|---|
| `audit` prints `RK-12` | Give the content to a prop of the table "Slots" |
| `audit` prints `RK-11` | Give the table, the list or the search field the `id` that the finding names. With no target, give the FilterBar `table` or `list` |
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
| `facts` prints `theme: 0 imports` and `theme from a layout component: none` | Import the theme 1 time in the file that starts the app |
| The app has more than 1 start file, such as 2 `index.html` files | Import the theme in each start file |
| `audit` prints `RK-08` for the prop `class` | Write `className`. The prop `class` takes the style of the part away |
| `facts` prints a mismatch | Install all `@odere-pro` packages again in 1 command |
| A style of the app with no layer changes the same element | Remove it, or change a `--ui-` variable |

## The mode is wrong

| Check | Fix |
|---|---|
| The `html` element has a fixed `data-mode` and the app has a switch | Remove the `data-mode` |
| The browser holds a saved mode from an earlier test | Remove the value from the storage of the page, and load it again |
| Only some parts are wrong: a style has a fixed colour | Run `audit`, and correct each `RK-02` |
| The light colours are in 1 of the 2 light blocks only | Run the skill `react-theme` |

## The page flashes in the wrong mode

| Check | Fix |
|---|---|
| `facts` prints `pre-paint script no` | Add the script. references/modes.md of the skill `react-setup` has the code for each kind of app |
| The script is in a component that only the browser draws | It does not run there. Put it in `index.html` or in the document of the server |
| The script is in the `body` or after a style sheet that loads slowly | Move it to the `head` |

## The side columns change their width after each load

| Check | Fix |
|---|---|
| `facts` prints `no file has the script sideColumns.prePaint` | Add the script to the `head`, as the heading "Needs" of the layout says |

## Something changed after an upgrade

| Check | Fix |
|---|---|
| The build stops, and `audit` prints `RK-08` | Use the replacement that the finding names, and give each prop that is missing |
| The type check finds no such export in `@odere-pro/ui-components-kit-core` | Read the changelog of that package. No command of this plugin finds it |
| The lines of text are wider | Set the width of the text as the facts of the layout say |
| A test does not find a control | The control can have a new name. Read the headings "Props" and "Accessibility" of its facts file |
| A part looks different, and no check has a finding | Compare the old and the new `theme.md`. A new look is not a fault, so ask the owner |

## The page is empty, or the server answers with error 500

| Check | Fix |
|---|---|
| The console names a prop with an empty or a wrong value | Read the table "Props" and the heading "Mistakes" of that component |
| The value comes from data | Correct the data, or show the empty state |
| The prop is from another version | Run `facts`, and use the props of the installed version |
| 1 part has the error, and the whole page is empty | Correct the part. Then put an error boundary around the page |
| The log of the server names a `.css` file with an unknown extension | Set `ssr.noExternal`. references/modes.md of the skill `react-setup` has the value |
| The error says that a function cannot go to a Client Component | Start the file that gives the function with `'use client'` |
| The error names 2 copies of React or a hook that is not valid | Install 1 version of `react` and `react-dom`. `facts` prints both |

## The console says that the server and the browser differ

| Check | Fix |
|---|---|
| The difference is `data-mode` on the `html` element | Set `suppressHydrationWarning` on the `html` element |
| The text holds a date, a random number or the width of the window | Compute it in an effect, or give the same value from the server |

## A component ignores a prop

| Check | Fix |
|---|---|
| `audit` prints `RK-08` for the prop | The installed version has no such prop. If the finding names a replacement, use it. If not, search the facts for the component that has the prop now |
| The prop is a native attribute, and the root of the component is not the control | Read the heading "Mistakes" of that component |
| The text shows braces, such as `{order}` | `audit` prints `RK-14`. Write a template literal |

## The page scrolls sideways on a phone

| Check | Fix |
|---|---|
| `audit` prints `RK-10` | Set `grid-template-columns: minmax(0, 1fr)` on that grid |
| A grid of `App.tsx` holds the page with the table | Set the same column on that grid |
| An element is wider than the page: compare each `getBoundingClientRect().right` with `innerWidth` | Remove its fixed width, or let the text wrap |

## The build does not find a package

| Check | Fix |
|---|---|
| `audit` prints `RK-09` | Add the package to `package.json`. A strict package manager hides a package that only a component needs |
| The package is in `package.json`, but not in `node_modules` | Run the install command of the package manager |

## An event does not arrive

| Check | Fix |
|---|---|
| `audit` prints `RK-13` | Write the prop that the finding names, such as `onConfirm` |
| The name is not in the table "Events" of the facts file | Use the name of the table |
| The event is `toggle` of a Disclosure, and the listener is on a parent | `toggle` does not bubble. Listen on the Disclosure |
| The page runs the function when it draws: `onConfirm={remove()}` | Give the function: `onConfirm={remove}` |
| The Dialog closes before the check of the server ends | Call `event.preventDefault()` before the first `await` |
| Another listener stops the event | Search the app for `stopPropagation` |
| A Button does not send its form | Write the prop `submit`, if the facts of the Button name it. If they do not, call `form.requestSubmit()` when the user presses it |
| A Button stays on its words for the wait and ignores each press | Set `sending` to `false` when the answer comes, also after an error |
| Enter does not send a form of 2 or more text fields | Write the prop `submit` on the Button, if its facts name it. If they do not, add `<button type="submit" hidden>Save</button>` to the form, with the text of the Button |
| The server gets the name of a file and no content | Read the heading "Needs" of the file component. React writes `encType` |

## A state does not follow a field

| Check | Fix |
|---|---|
| `audit` prints `RK-13` for a `value` with no `onChange` | Add `onChange={(_, value) => setName(value)}`. With no `onChange`, the prop is only the first value |
| The state holds an object, and not the text | `onChange={setName}` gives the event. Take the second value |
| The state is right, but the page shows the old one | The code changed the array or the object. Make a new one |

## A field loses its text

| Check | Fix |
|---|---|
| The form has an `action`, and the fields are empty after it | Give each value back in `defaultValue` |
| The field loses the focus after each letter | A component is written inside another component. Move it out |
| The page loads again after the send | Call `event.preventDefault()` in `onSubmit` |

## A part shows the data of the last record

| Check | Fix |
|---|---|
| A `useState(…)` copies a prop | Compute the value from the prop. React keeps the state when the component stays in its place |
| A form part keeps the text of the last record | Give the form component `key={order.id}` |
| An effect does the work of 1 record | Name the `id` in the list of the effect |
| The items of a list change places, and the state stays | Take the `key` from the data, not from the index |
| The page is right, and a page with that part alone shows the fault too | It is a fault of the library. Report the version and the page |

## Something runs 2 times

| Check | Fix |
|---|---|
| It occurs in development only, and `StrictMode` is on | It is the test of React. Give the effect a function that stops its work |
| It occurs in the build too | Search for 2 listeners: 1 on the part and 1 on an element around it |
