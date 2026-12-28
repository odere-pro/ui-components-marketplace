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
| A menu or a panel | Open it with Enter, use the arrow keys, close it with Escape, and assert that the focus is on its button again |
| The keyboard | `Tab` to the control, `toBeFocused`, then `Enter` |
| Both modes | `test.use({ colorScheme })`, and 1 press on the switch |
| The mode stays | Load the page again and compare the background of the `html` element |
| Accessibility | Run `axe-core` on the page in each mode |
| Narrow page | At 390 px and 320 px, `scrollWidth` of the document is not more than `clientWidth` |
| Page change | Go to another page with a link and back, then do the action again |
| A component that shows more than 1 record | Go from 1 record to another one, and assert the text and the value of each field |
| A value that the state holds | `fill` the field, and assert what the page shows from the state, not only the field |

## Rules

- Set the mode and the width before the page loads. A change after the load starts a colour transition, and a check in it gives a wrong contrast fault.
- Set `reducedMotion: 'reduce'`. The tests then do not wait for motion.
- Use no fixed sleep. Wait for the text or the role that must come.
- Do not find a part by a `ui-` class or a `data-part`. A new version can change them.
- `axe-core` finds a part of the faults only. Do the task 1 time with the keyboard.
