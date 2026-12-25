---
description: "What SvelteKit keeps when the page changes, for the skill svelte-compose."
tags: [reference, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# When the page changes

Bottom line: SvelteKit keeps the components when only the parameter of a route changes. A value that you read 1 time then stays the value of the last page.

A link from `/orders/one` to `/orders/two` uses the same `+page.svelte` in the route `/orders/[id]`. The props change, and the script does not run again.

| Code | After the link to `two` |
|---|---|
| `let id = $state(params.id)` | It stays `one` |
| `const id = $derived(params.id)` | It is `two` |
| `<Field value={order.name} />` after the user typed in it | It keeps the text of the user |
| The same Field in `{#key params.id}…{/key}` | It is new, and it shows the value of `two` |

`svelte-check` warns about the first row with the code `state_referenced_locally`. No check finds the row of the Field.

## What to do

1. Write each value that follows from `params` or `data` with `$derived`.
2. Put a form of 1 record in `{#key}` with the `id` of that record.
3. Put a Dialog and a Toast of the whole app in the layout. Keep their state in the layout too.
4. Set the title of each page. A screen reader reads it after the change.

## What needs no work

- The parts of the library work after a page change, also a part that stays in the layout.
- A page of another route is new. Its `$state` starts again.
- The mode stays. Import the theme in the root layout only, and the style stays too.

Measured with SvelteKit 3.7.0 in Chromium.
