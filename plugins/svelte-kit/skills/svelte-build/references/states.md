---
description: "The states of a part and how to show each one, for the skill svelte-build."
tags: [reference, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# The states of a part

Bottom line: a part is done when it shows its data, no data, an error, a wait and a long text. Write each state before you say that the part is done.

| State | What the user must see | How to find the component |
|---|---|---|
| No data | Why the place is empty, and 1 next step | `EmptyState` in `index.md` |
| Error of a load | What went wrong, and a way to try again | `ErrorNote` in `index.md` |
| Error of a form value | The message at the field, and the value that the user wrote | See "The error of a form value" below |
| More than 1 error in a form | Each error in 1 list, with a link to its field | `ErrorSummary` in `index.md`, if it is there |
| A value that an agent filled | Who filled it, until the user changes it | The prop `filledLabel` of the form part, if the facts name it |
| Wait | Words that say what the app does now | The table "Props" of the component, such as `sendingLabel` of the Button, or a text with `role="status"` |
| Long text | The whole text or a clear cut, and no sideways scroll | A test with a name of 60 characters and a word of 40 |
| Many rows | A name for the table, and a filter or pages | The pattern for a table with a filter. For pages, the need "A list has more rows than 1 page shows" in `index.md` |
| A sum of the rows | A last row that a filter does not hide | The prop `total` of the table, if the facts name it |

## The error of a form value

Give the error to the props `message` and `invalidLabel` of the part. The text shows, and the part gets its invalid state. The value `undefined` takes the message away.

- **The browser checks the form:** keep the error in `$state`. The example in the facts file of the Field shows it.
- **The server checks the form:** use a form action of SvelteKit. It works also before the script of the page loads.

```svelte
<script lang="ts">
  import { enhance } from '$app/forms';
  import Button from '@odere-pro/ui-components-kit-svelte/Button.svelte';
  import Field from '@odere-pro/ui-components-kit-svelte/Field.svelte';
  import type { PageProps } from './$types';

  const { form }: PageProps = $props();
</script>

<form method="post" novalidate {@attach enhance()}>
  <Field
    label="Store name (required)"
    name="name"
    value={form?.name}
    message={form?.message}
    invalidLabel="Error."
    required
  />
  <Button label="Save the store" seal submit />
</form>
```

The action in `+page.server.ts` gives the value and the message back:

```ts
import { fail } from '@sveltejs/kit';
import type { Actions } from './$types';

export const actions: Actions = {
  default: async ({ request }) => {
    const name = String((await request.formData()).get('name') ?? '').trim();
    if (name === '') return fail(400, { name, message: 'Enter the name of the store.' });
    return { saved: name };
  },
};
```

- `value` is the first value only. After that, the element owns it, so the text of the user stays.
- Send the form with the prop `submit` of the Button. Enter then sends it too, also with no script. The attribute `type="submit"` has no effect.
- If the facts of the Button do not name `submit`, call `event.currentTarget.form?.requestSubmit()` in its `onclick`. Then add `<button type="submit" hidden>` with the same text: Enter needs it in a form of 2 or more text fields.
- Before SvelteKit 3.7, write `use:enhance` in place of `{@attach enhance()}`.
- Give each part with a check its own error text. Then move the focus to the first wrong part. An ErrorSummary moves the focus itself, so do not move it too. If a server made the page again, its facts name `autofocus` for that.
- A server never gives a file back. After an error, ask for the file again.
- Do not use an ErrorNote for 1 field. It is for a load that failed.

## Rules

- Show 1 of the states in the place of the data: `{#if failed}…{:else if rows.length === 0}…{:else}…{/if}`.
- Set the level of the heading in each state. The headings of the page must keep their order.
- The width of a line of text comes from a `--ui-` variable that the facts of the layout name. Do not set it in `px`.
- Do not show an empty table. A table with no row says nothing.
- Do not use an error text such as "Something went wrong". Say what the user can do.
- Show the wait while SvelteKit loads the next page: `navigating.to` of `$app/state` is then not `null`.
- Change the data 1 time for each state and look at the page.
