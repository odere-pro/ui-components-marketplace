---
description: "Content, events, form values, classes and texts with braces, for the skill react-build."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# How a page gives content and gets events

Bottom line: the build and the page show no error for a wrong prop, event or place. The part drops it, so compare each one with the facts file.

| Need | Write | Wrong form, and what the user sees |
|---|---|---|
| Content in a named place | A prop with the name of the table "Slots": `actions={<Button label="Open" />}` | `slot="actions"` on a child: the content shows in the wrong place |
| More than 1 element in a place | 1 fragment: `left={<><AppNav … /><ModeSwitch … /></>}` | A name that the table does not have: the content does not show |
| The main content | The content between the tags. It is the prop `children` | Content in a component with no `children` in "Slots": it does not show |
| An event | `onConfirm={remove}`, with the exact name of the column "Prop" in the table "Events" | `onconfirm` or `on:confirm`: nothing occurs |
| Stop the reaction of a part | `event.preventDefault()` before the first `await` | After an `await`: the part has already closed |
| A value that the page uses at once | `value={name}` and `onChange={(_, value) => setName(value)}` | `value={name}` alone: the field takes the text, and the state stays old |
| A value that only the form sends | `defaultValue="Harbour"` and `name` | `onChange={setName}`: the state holds the event, and not the text |
| The root element of a part | `ref={place}` | A search with `document.querySelector` finds the wrong part after a change |
| A class | `className="wide"` | `class="wide"`: the part loses its own style |
| A text with a value | ``label={`Delete ${order}`}`` | `label="Delete {order}"`: the user sees the braces |
| A text with a place of the part | `count="{shown} of {total} rows in {caption}"`, if the facts file names the places | A template literal: the page fails, because no variable `shown` exists |
| An icon of `@odere-pro/ui-components-kit-icons` | `<Icon svg={add16} />` | `{add16}`: the user sees the code of the icon |

A browser gave the results for content, events, form values, braces, icons and classes, with React 19.3 and version 0.5.0 of the library.

## The value of a form control

A form control with 1 value works in 2 ways. The table "Props" names the pair for it: `value`, `values` or `checked`, and the same name with `default` in front. If the table names no such pair, the component owns the value. The TagField is an example. Its headings "Needs" and "Events" say how the page follows it.

| Way | Props | Use it when |
|---|---|---|
| Your state holds the value | `value` and `onChange` | The page shows, checks or changes the value while the user types |
| The control holds the value | `defaultValue` | Only the form sends the value |

- Do not give both `value` and `defaultValue`.
- `onChange` gets the event first and the new value second.
- A reset of the form also calls `onChange`. The state then gets the first value again.
- Some HTML names stay in lower case on a part, such as `autocomplete`. The table "Props" gives the form.

## Where the code runs

- In an app with Server Components, a file that uses a hook or gives a function starts with `'use client'`.
- In an app with no server, such as Vite alone, the line is not necessary.
- A Server Component can draw each part, and give it text, data and content.

## Which check finds what

| Fault | `audit` | `tsc` | `vite build` |
|---|---|---|---|
| A wrong value of a prop, such as `variant="primary"` | Yes | Yes | No |
| A prop that the component does not have | If another component has it | Yes | No |
| `class` on a component | Yes | Yes | No |
| `onconfirm` or `on:confirm` | Yes | Yes | No |
| `slot="…"` on a child | Yes | No | No |
| Content in a part with no `children` | Yes | Yes | No |
| `value={name}` with no `onChange` | Yes | No | No |
| `onChange={setName}` | Yes | Yes | No |
| `"{order}"` in quotes, with a variable `order` | Yes | No | No |
| An empty label | No | No | No |

So a green build proves little here. Run `audit` and the type check, and look at the page. An app with `.jsx` files has no type check, and then `audit` is the only one.
