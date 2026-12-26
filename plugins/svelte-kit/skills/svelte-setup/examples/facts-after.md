---
description: "Example run of the facts command for the skill svelte-setup: the same app after the setup."
tags: [example, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Example: `python3 -m ui_svelte.facts --root tests/fixtures/shop-clean`

The same app after the setup. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: core 0.5.0, css 0.5.0, icons 0.5.0, markdown 0.5.0, svelte 0.5.0, tokens 0.5.0
framework: svelte 5.63.0, kit 3.7.0
mismatch: none
facts: ../node_modules/@odere-pro/ui-components-kit-svelte/dist/facts/index.md
theme: 0 imports
theme from a layout component: Frame in src/routes/+layout.svelte:24
page: src/app.html:2 lang "en", data-mode none, pre-paint script yes
facts: 0 findings
```

Exit code: 0.
