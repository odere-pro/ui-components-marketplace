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

## Who owns the state

Read the headings "Needs" and "Events" of each part. They say if the page or the part keeps the state.

| What the facts say | Who owns the state | What the page does after the event |
|---|---|---|
| The page owns the list, or the part keeps no state, such as the Pager | The page | Changes its data. Then it shows the new state with the function of core that "Needs" names, or with a new page from the server |
| The part adds or removes the entry itself, such as the TagField | The part | Nothing. To save first, it cancels the event, and then gives the saved list to the function that "Needs" names |

If a press changes nothing on the screen, the page owns the state and has no listener.

## Rules

- The event `toggle` of a Disclosure is a native event and does not bubble. Listen on the element. If the app has the `ClientRouter`, add the listener in `astro:page-load`: with no `ClientRouter`, that event does not occur.
- Find an element at the time of the event, not at the start of the script.
- Give the app its own `id` or `data-` attribute. Do not search for a `ui-` class or a `data-part`: a new version can change them.
- To keep a part open after a wrong value, call `event.preventDefault()`. The table "Events" says which events allow it. Call it before the first `await`.
- A text of a user or an agent goes into the page with `textContent`, never as HTML.
