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
| More than 1 error in a form | Each error in 1 list, with a link to its field | `ErrorSummary` in `index.md`, if it is there |
| A value that an agent filled | Who filled it, until the user changes it | The prop `filledLabel` of the form part, if the facts name it |
| Wait | Words that say what the app does now | The table "Props" of the component, such as `sendingLabel` of the Button, or a text with `role="status"` |
| Long text | The whole text or a clear cut, and no sideways scroll | A test with a name of 60 characters and a word of 40 |
| Many rows | A name for the table, and a filter or pages | The pattern for a table with a filter. For pages, the need "A list has more rows than 1 page shows" in `index.md` |
| A sum of the rows | A last row that a filter does not hide | The prop `total` of the table, if the facts name it |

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
        sendingLabel="Saving the store"
        sending={isPending}
        seal
        submit
      />
    </form>
  );
}
```

- React empties each control with no state after an action, also after an error. Give each value back in `defaultValue`.
- Send the form with the prop `submit` of the Button. Enter then sends it too. The attribute `type="submit"` has no effect.
- Do not set `disabled` during the send, because the Button then loses the focus. Set `sending`, if the facts name it.
- If the facts of the Button do not name `submit`, call `event.currentTarget.form?.requestSubmit()` in its `onClick`. Then add `<button type="submit" hidden>` with the same text: Enter needs it in a form of 2 or more text fields.
- With `onSubmit`, call `event.preventDefault()` first. If you do not, the browser loads the page again.
- Give each part with a check its own error text. Then move the focus to the first wrong part. An ErrorSummary moves the focus itself, so do not move it too. If a server made the page again, its facts name `autoFocus` for that.
- A browser never keeps a file after an action. After an error, ask for the file again.
- Do not use an ErrorNote for 1 field. It is for a load that failed.

## Rules

- Show 1 of the states in the place of the data: `failed ? … : rows.length === 0 ? … : …`.
- Do not write `rows.length && …`. With no row, the user sees the number 0.
- Set the level of the heading in each state. The headings of the page must keep their order.
- The width of a line of text comes from a `--ui-` variable that the facts of the layout name. Do not set it in `px`.
- Do not show an empty table. A table with no row says nothing.
- Do not use an error text such as "Something went wrong". Say what the user can do.
- Put an error boundary around the page. With none, an error in 1 part makes the whole page empty.
- Change the data 1 time for each state and look at the page.
