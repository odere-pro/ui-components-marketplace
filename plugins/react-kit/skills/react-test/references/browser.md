---
description: "How to test a page in a browser, for the skill react-test."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Test a page in a browser

Bottom line: open the built page, find each part by its role and name, and assert what the user sees. The example page-test.md is a full test file.

## Start the built page

```ts
export default defineConfig({
  testDir: 'tests',
  use: { baseURL: 'http://localhost:4173' },
  webServer: {
    command: 'npx vite build && npx vite preview',
    url: 'http://localhost:4173',
  },
});
```

- `vite preview` uses port 4173. If a server of the app renders the pages, start that server in place of it.
- With no server render, the page is empty until its script runs. Wait for the heading of the page before you press a key.
- An error in 1 component makes the whole page empty, if no error boundary is around it. So let a test fail on each `pageerror`.

## What to test

| Check | How |
|---|---|
| A part is there | `getByRole` with the name from the label that you gave it |
| A dialog | Open it with its button, find the button in `getByRole('dialog')`, and assert the result on the page |
| A form | Send a wrong value, and assert the message and the value that stays |
| A file | `setInputFiles` on the control with a small file, then send the form and assert what the server gets |
| A menu | Open it with Enter, use the arrow keys, close it with Escape, and assert that the focus is on its button again |
| A panel | Open it with Enter, and assert that the focus is on its first field. Escape brings it back to the button |
| Tabs with panels | `Tab` stops 1 time in the row. The arrow keys, Home and End change the tab. If a tab can close, press Delete |
| A part that opens in its place | Press Enter on its heading, and assert that the content is visible |
| The note of a table row | Open it with Enter or Space on the row, and close it with Escape |
| The pages of a list | Press the next page. Assert the rows, the text of the range and the focus |
| A field for many entries | Write a text and press Enter. In the empty field, press Backspace 2 times, and assert that the last entry is gone |
| Cards that the user arranges | Move 1 card with its button, and assert the order and the focus. Then remove it |
| The keyboard | `Tab` to the control, `toBeFocused`, then `Enter` |
| Both modes | `test.use({ colorScheme })`. Find the switch by its label and press it. Assert `aria-pressed`: it is `true` in the dark mode |
| The mode stays | Load the page again and compare the background of the `html` element |
| Accessibility | Run `axe-core` on the page in each mode |
| Narrow page | At 390 px and 320 px, `scrollWidth` of the document is not more than `clientWidth` |
| A page with an outline on the right | At 1200 px and at 1280 px, the user sees the outline 1 time. The column shows from 1266 px |
| Page change | Go to another page with a link and back, then do the action again |
| A component that shows more than 1 record | Go from 1 record to another one, and assert the text and the value of each field |
| A value that the state holds | `fill` the field, and assert what the page shows from the state, not only the field |

## Rules

- Set the mode and the width before the page loads. A change after the load starts a colour transition, and a check in it gives a wrong contrast fault.
- Set `reducedMotion: 'reduce'`. The tests then do not wait for motion.
- Use no fixed sleep. Wait for the text or the role that must come.
- Do not find a part by a `ui-` class or a `data-part`. A new version can change them.
- `axe-core` finds a part of the faults only. Do the task 1 time with the keyboard.
