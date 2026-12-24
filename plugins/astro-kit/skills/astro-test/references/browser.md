---
description: "How to test a page in a browser, for the skill astro-test."
tags: [reference, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# Test a page in a browser

Bottom line: open the built page, find each part by its role and name, and assert what the user sees. The example page-test.md is a full test file.

## Start the built page

```ts
export default defineConfig({
  testDir: 'tests',
  use: { baseURL: 'http://localhost:4321' },
  webServer: {
    command: 'npx astro build && npx astro preview --ignore-lock',
    url: 'http://localhost:4321',
  },
});
```

Astro 7.5.2 puts `astro preview` in the background when an agent starts it. The test tool then sees a server that stopped. The flag `--ignore-lock` keeps the server in the foreground.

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
| Page change | With the `ClientRouter`: go to another page and back, then do the action again |

## Rules

- Set the mode and the width before the page loads. A change after the load starts a colour transition, and a check in it gives a wrong contrast fault.
- Set `reducedMotion: 'reduce'`. The tests then do not wait for motion.
- Use no fixed sleep. Wait for the text or the role that must come.
- Do not find a part by a `ui-` class or a `data-part`. A new version can change them.
- `axe-core` finds a part of the faults only. Do the task 1 time with the keyboard.
