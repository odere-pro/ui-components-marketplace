---
description: "Example run of the facts command for the skill svelte-upgrade: an upgrade that stopped in the middle: 2 versions of 1 package."
tags: [example, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Example: `python3 -m ui_svelte.facts --root tests/fixtures/shop-mixed`

An upgrade that stopped in the middle: 2 versions of 1 package. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: core 0.0.0, css 0.0.0, 0.1.0, icons 0.0.0, markdown 0.0.0, svelte 0.0.0, tokens 0.0.0
framework: svelte 5.63.0, kit 3.7.0
mismatch: @odere-pro/ui-components-kit-css is installed 2 times: 0.0.0, 0.1.0
facts: ../node_modules/@odere-pro/ui-components-kit-svelte/dist/facts/index.md
theme: 1 import (src/routes/+layout.svelte:2)
theme from a layout component: none
page: src/app.html:2 lang "en", data-mode none, pre-paint script no
finding: @odere-pro/ui-components-kit-css is installed 2 times: 0.0.0, 0.1.0
facts: 1 finding
```

Exit code: 1.
