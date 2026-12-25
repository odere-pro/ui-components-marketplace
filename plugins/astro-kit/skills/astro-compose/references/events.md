---
description: "How to join the events of the parts, for the skill astro-compose."
tags: [reference, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# Join the events

Bottom line: put 1 listener on `document` for each event, and compare the `id` of the target. It works with 1 part, with 20 parts and after a page change.

## The method

1. Read the table "Events" in the facts file of each part. It gives the name, the content of `event.detail`, and if the page can cancel the event.
2. Write 1 line for each event: who sends it, what the page does, what the user sees.
3. Do the work first, then show the result. An action that failed gets an error text, not a message of success.
4. Read the heading "Needs". Some parts need a call of `@odere-pro/ui-components-kit-core` to change their state.

```ts
document.addEventListener('confirm', async ({ target }) => {
  if ((target as HTMLElement).id !== 'archive') return;
  await archive();
  tell('The closed stores are in the archive', 'Undo');
});
```

## Why the listener is on `document`

- The events bubble, so `document` gets each one.
- With the Astro `ClientRouter`, a page change replaces the elements. A module script does not run again. A listener on an element is then lost, and a listener on `document` stays.
- Two parts can send an event with the same name. The `id` tells them apart.

## Rules

- Find an element at the time of the event, not at the start of the script.
- Give the app its own `id` or `data-` attribute. Do not search for a `ui-` class or a `data-part`: a new version can change them.
- To keep a part open after a wrong value, call `event.preventDefault()`. The table "Events" says which events allow it. Call it before the first `await`.
- A text of a user or an agent goes into the page with `textContent`, never as HTML.
