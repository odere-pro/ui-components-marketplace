---
description: "Example run of the facts command for the skill svelte-debug: a page that stays dark: the last finding is the cause."
tags: [example, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Example: `python3 -m ui_svelte.facts --root tests/fixtures/shop-faults`

A page that stays dark: the last finding is the cause. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: core 0.0.0, css 0.0.0, icons 0.0.0, markdown 0.0.0, svelte 0.0.0, tokens 0.0.0
framework: svelte 5.63.0, kit 3.7.0
mismatch: none
facts: ../node_modules/@odere-pro/ui-components-kit-svelte/dist/facts/index.md
theme: 2 imports (src/routes/+layout.svelte:2, src/routes/+page.svelte:2)
theme from a layout component: none
page: src/app.html:2 lang none, data-mode "dark", pre-paint script no
finding: the theme is imported 2 times: keep 1 import, in the root layout
finding: src/app.html:2 has no lang on the html element
finding: src/app.html:2 has a fixed data-mode and the app has a ModeSwitch: remove the data-mode
facts: 3 findings
```

Exit code: 1.
