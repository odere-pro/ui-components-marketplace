---
description: "What React keeps when the page or the record changes, for the skill react-compose."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# When the page or the record changes

Bottom line: React keeps the state of a component that stays in the same place. A value that you read 1 time then stays the value of the last record.

A router that goes from `/orders/one` to `/orders/two` draws the same component with other props. A list with a detail view does the same after a click.

| Code | After the change to `two` |
|---|---|
| `const [title] = useState(order.title)` | It stays the title of `one` |
| `const title = order.title` | It is the title of `two` |
| `<Field defaultValue={order.store} />` after the user typed in it | It keeps the text of the user |
| `<Field value={store} onChange={…} />` with `useState(order.store)` | It keeps the text of the user |
| The same form in a component with `key={order.id}` | It is new, and it shows the values of `two` |

A browser gave these results with React 19.3. No type check and no build finds a row of the table.

## What to do

1. Compute each value that follows from the props. Do not copy a prop to `useState`.
2. Put the form of 1 record in its own component, and give it `key={order.id}`.
3. Put a Dialog and a Toast of the whole app in the component around all pages. Keep their state there too.
4. Set the title of each page with `<title>`. React puts it in the `head`, and a screen reader reads it after the change.
5. If an effect loads a record, name the `id` in its list. Ignore the answer of an older request.

## What needs no work

- The parts of the library work after a page change, also a part that stays in the layout.
- A component of another type is new. Its state starts again.
- The mode stays. Import the theme 1 time in the file that starts the app, and the style stays too.
