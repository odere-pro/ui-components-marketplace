---
description: "The states of a part and how to show each one, for the skill react-build."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# The states of a part

Bottom line: a part is done when it shows its data, no data, an error, a wait and a long text. Write each state before you say that the part is done.

| State | What the user must see | How to find the component |
|---|---|---|
| No data | Why the place is empty, and 1 next step | `EmptyState` in `index.md` |
| Error of a load | What went wrong, and a way to try again | `ErrorNote` in `index.md` |
| Error of a form value | The message at the field, and the value that the user wrote | See "The error of a form value" below |
| Wait | Words that say what the app does now | The table "Props" of the component, or a text with `role="status"` |
| Long text | The whole text or a clear cut, and no sideways scroll | A test with a name of 60 characters and a word of 40 |
| Many rows | A name for the table, and a filter or pages | The pattern for a table with a filter |

## The error of a form value

Give the error to the props `message` and `invalidLabel` of the part. The text shows, and the part gets its invalid state. The value `undefined` takes the message away.

- **`onSubmit` checks the form:** keep the error in `useState`. The example in the facts file of the Field shows it.
- **An action checks the form:** use `useActionState`. The function of the action can run in the browser or on a server.

```tsx
'use client';

import { useActionState } from 'react';
import Button from '@odere-pro/ui-components-kit-react/Button';
import Field from '@odere-pro/ui-components-kit-react/Field';

type Answer = { name: string; message?: string };

const save = async (_: Answer, data: FormData): Promise<Answer> => {
  const name = String(data.get('name') ?? '').trim();
  if (name === '') return { name, message: 'Enter the name of the store.' };
  await fetch('/api/stores', { method: 'POST', body: data });
  return { name: '' };
};

export default function StoreForm() {
  const [answer, send, isPending] = useActionState(save, { name: '' });
  return (
    <form action={send} noValidate>
      <Field
        label="Store name (required)"
        name="name"
        defaultValue={answer.name}
        message={answer.message}
        invalidLabel="Error."
        required
      />
      <Button
        label="Save the store"
        seal
        disabled={isPending}
        onClick={(event) => event.currentTarget.form?.requestSubmit()}
      />
      <button type="submit" hidden>
        Save the store
      </button>
    </form>
  );
}
```

- React empties each control with no state after an action, also after an error. Give each value back in `defaultValue`.
- A Button does not send a form, also with `type="submit"`. Call `requestSubmit()`.
- Keep the hidden button. Enter sends a form of 2 or more text fields only when a submit button exists.
- With `onSubmit`, call `event.preventDefault()` first. If you do not, the browser loads the page again.
- Give each part with a check its own error text. Then move the focus to the first wrong part.
- A browser never keeps a file after an action. After an error, ask for the file again.
- Do not use an ErrorNote for 1 field. It is for a load that failed.

## Rules

- Show 1 of the states in the place of the data: `failed ? … : rows.length === 0 ? … : …`.
- Do not write `rows.length && …`. With no row, the user sees the number 0.
- Set the level of the heading in each state. The headings of the page must keep their order.
- Do not show an empty table. A table with no row says nothing.
- Do not use an error text such as "Something went wrong". Say what the user can do.
- Put an error boundary around the page. With none, an error in 1 part makes the whole page empty.
- Change the data 1 time for each state and look at the page.
