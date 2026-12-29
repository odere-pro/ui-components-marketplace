---
description: "How to join the parts with state and events, for the skill react-compose."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Join the parts

Bottom line: an event changes the state of the page, and the props of the other parts follow it. A page needs no `document.addEventListener` and no search for an element.

## The method

1. Read the table "Events" in the facts file of each part. It gives the prop, the content of `event.detail`, and if the page can cancel the event.
2. Write 1 line for each event: who sends it, what the page does, what the user sees.
3. Put the state in the nearest component that holds all parts that use it.
4. Do the work first, then show the result. An action that failed gets an error text, not a message of success.
5. Read the heading "Needs". Some parts need a prop or an attribute that names another part, such as `table` or `list` of the FilterBar.

```tsx
const [message, setMessage] = useState<string>();

const archive = async () => {
  await send(true);
  setMessage('The closed stores are in the archive');
};

return (
  <>
    <Dialog {...question} onConfirm={archive} />
    <Toast message={message} closeLabel="Close the message" onDismiss={() => setMessage(undefined)} />
  </>
);
```

## Who owns the state

Read the headings "Needs" and "Events" of each part. They say if the page or the part keeps the state.

| What the facts say | Who owns the state | What the page does after the event |
|---|---|---|
| The page owns the list, or the part keeps no state, such as the Pager | The page | Changes its state with a new array or object, and the props of the part follow it |
| The part adds or removes the entry itself, such as the TagField | The part | Nothing. To save first, it cancels the event, and then gives the saved list to the function that "Needs" names |

If a press changes nothing on the screen, the page owns the state and has no listener.

## Rules

- Write the exact name of the column "Prop": `confirm` is `onConfirm`, and `summaryToggle` is `onSummaryToggle`.
- Keep a value such as `working`, `message` or `open` in `useState`. Compute a value that follows from it in the function of the component, with no second state.
- If the new state needs the old one, give a function: `setOrders((before) => [...before, order])`.
- Do not change an array or an object of the state. Make a new one, or React does not draw the page again.
- Set the `message` of a Toast back to `undefined` in `onDismiss`. The same text can then show a second time.
- To keep a part open after a wrong value, call `event.preventDefault()`. The table "Events" says which events allow it. Call it before the first `await`.
- An event bubbles. If 1 element holds 20 cards, put 1 listener on each card and give it the order: `onOpen={() => open(order)}`.
- The event `toggle` of a Disclosure is a native event and does not bubble. Listen on the Disclosure, not on a parent.
- Give each item of a list a `key` from its data, such as the number of the order. The index moves the state to a different item.
- A text of a user or an agent goes into the page as `{text}`, never with `dangerouslySetInnerHTML`.
- A script that must open a part calls the function of `@odere-pro/ui-components-kit-core` that the heading "Needs" names. Get the element with `ref`.

## Effects

- Do the work of an event in its listener, not in `useEffect`. A listener runs 1 time for each event.
- `StrictMode` runs each effect 2 times in development. Give an effect that starts something a function that stops it.
- If a request starts 2 times only in development, `StrictMode` is the cause. Do not remove `StrictMode`: stop the first request in the function that the effect returns.
