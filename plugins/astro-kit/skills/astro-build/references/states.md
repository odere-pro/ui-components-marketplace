---
description: "The states of a part and how to show each one, for the skill astro-build."
tags: [reference, astro-kit]
timestamp: 2026-12-23T12:00:00Z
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

A form part writes its `message` when the page is made. The place of the check decides what to do:

- **The server checks the form:** send the form, and make the page again with `value`, `message` and `invalidLabel`.
- **The browser checks the form:** use the function that sets the message. The heading "Needs" of the part names it, and the example in the facts file of the Field shows it. Use this way when you can.
- **The browser checks the form, and the facts name no such function:** keep the text of the error beside the part and hide it. Then set 2 standard attributes on the control. The part shows the state from `aria-invalid`.

## When the facts name no function for the message

This way works for each part that holds 1 native control: a short text, a long text, a list of options or a file. `form.elements.namedItem(name)` gives the control.

```astro
<form id="store-form" novalidate>
  <Field label="Store name (required)" name="store" required />
  <p id="store-error" class="error" hidden>Enter the name of the store.</p>
  <Button label="Send the store" submit />
</form>

<script>
  document.addEventListener('submit', (event) => {
    const form = event.target as HTMLFormElement;
    if (form.id !== 'store-form') return;
    event.preventDefault();
    const store = form.elements.namedItem('store') as HTMLInputElement;
    const error = document.getElementById('store-error') as HTMLElement;
    const empty = store.value.trim() === '';
    error.hidden = !empty;
    store.setAttribute('aria-invalid', String(empty));
    store.setAttribute('aria-describedby', error.id);
    if (empty) store.focus();
  });
</script>
```

- Give each part with a check its own error text. Mark each wrong part, then move the focus to the first one. An ErrorSummary moves the focus itself, so do not move it too.
- Send the form with the prop `submit` of the Button. Enter then sends it too. The attribute `type="submit"` has no effect.
- If the facts of the Button do not name `submit`, give the Button an `id` and call `form.requestSubmit()` in a listener for `click`. Then add `<button type="submit" hidden></button>`: Enter needs it in a form of 2 or more text fields.
- A group of answers has no single control. Put its error text beside the group, and move the focus to its first answer.
- A server never gives a file back. After an error, ask for the file again.
- If the part has a `help`, keep its `id` in `aria-describedby` after the `id` of the error.
- Style the text with `--ui-color-agent-error` for an edge and `--ui-color-text` for the words.
- Do not use an ErrorNote for 1 field. It is for a load that failed.
- Do not add an element inside the part, and do not look for its `data-part`.

## Rules

- Show 1 of the states in the place of the data: `failed ? … : rows.length === 0 ? … : …`.
- Set the level of the heading in each state. The headings of the page must keep their order.
- The width of a line of text comes from a `--ui-` variable that the facts of the layout name. Do not set it in `px`.
- Do not show an empty table. A table with no row says nothing.
- Do not use an error text such as "Something went wrong". Say what the user can do.
- The build shows only the state of the build data. Change the data 1 time for each state and look at the page.
