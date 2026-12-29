---
description: "How to join the parts with state and events, for the skill svelte-compose."
tags: [reference, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Join the parts

Bottom line: an event changes `$state`, and the props of the other parts follow it. A page needs no `document.addEventListener` and no search for an element.

## The method

1. Read the table "Events" in the facts file of each part. It gives the name, the content of `event.detail`, and if the page can cancel the event.
2. Write 1 line for each event: who sends it, what the page does, what the user sees.
3. Do the work first, then show the result. An action that failed gets an error text, not a message of success.
4. Read the heading "Needs". Some parts need a prop or an attribute that names another part, such as `table` or `list` of the FilterBar.

```svelte
<script lang="ts">
  let message: string | undefined = $state();

  const archive = async () => {
    await send(true);
    message = 'The closed stores are in the archive';
  };
</script>

<Dialog {...question} onconfirm={archive} />
<Toast {message} closeLabel="Close the message" ondismiss={() => (message = undefined)} />
```

## Who owns the state

Read the headings "Needs" and "Events" of each part. They say if the page or the part keeps the state.

| What the facts say | Who owns the state | What the page does after the event |
|---|---|---|
| The page owns the list, or the part keeps no state, such as the Pager | The page | Changes its `$state`, and the props of the part follow it |
| The part adds or removes the entry itself, such as the TagField | The part | Nothing. To save first, it cancels the event, and then gives the saved list to the function that "Needs" names |

If a press changes nothing on the screen, the page owns the state and has no listener.

## Rules

- Write `on` and the exact name of the event: `confirm` is `onconfirm`, and `summaryToggle` is `onsummaryToggle`.
- Keep a value such as `working`, `message` or `open` in `$state`. A value that follows from it is `$derived`.
- Set the `message` of a Toast back to `undefined` in `ondismiss`. The same text can then show a second time.
- To keep a part open after a wrong value, call `event.preventDefault()`. The table "Events" says which events allow it. Call it before the first `await`.
- An event bubbles. If 1 element holds 20 cards, put 1 listener on each card and give it the order: `onopen={() => open(order)}`.
- The event `toggle` of a Disclosure is a native event and does not bubble. Listen on the Disclosure, not on a parent.
- A text of a user or an agent goes into the page as `{text}`, never with `{@html}`.
- A script that must open a part calls the function of `@odere-pro/ui-components-kit-core` that the heading "Needs" names. Get the element with `{@attach}`.
- Keep the state of 1 user in the component. A `$state` in a `.svelte.ts` module lives on the server too, and all users share it there.
