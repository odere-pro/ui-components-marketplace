---
description: "Example run of the facts command for the skill astro-upgrade: an upgrade that stopped in the middle: 2 versions of 1 package."
tags: [example, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# Example: `python3 -m ui_astro.facts --root tests/fixtures/shop-mixed`

An upgrade that stopped in the middle: 2 versions of 1 package. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: astro 0.5.0, core 0.5.0, css 0.5.0, 0.6.0, icons 0.5.0, markdown 0.5.0, tokens 0.5.0
framework: astro 7.5.2
mismatch: @odere-pro/ui-components-kit-css is installed 2 times: 0.5.0, 0.6.0
facts: ../node_modules/@odere-pro/ui-components-kit-astro/dist/facts/index.md
theme: 1 import (src/layouts/App.astro:2)
theme from a layout component: none
page: src/layouts/App.astro:6 lang "en", data-mode none, pre-paint script no
finding: @odere-pro/ui-components-kit-css is installed 2 times: 0.5.0, 0.6.0
facts: 1 finding
```

Exit code: 1.
