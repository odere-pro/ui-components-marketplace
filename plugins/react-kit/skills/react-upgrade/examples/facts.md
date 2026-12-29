---
description: "Example run of the facts command for the skill react-upgrade: an upgrade that stopped in the middle: 2 versions of 1 package."
tags: [example, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Example: `python3 -m ui_react.facts --root tests/fixtures/shop-mixed`

An upgrade that stopped in the middle: 2 versions of 1 package. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: core 1.0.0, css 1.0.0, 1.1.0, icons 1.0.0, markdown 1.0.0, react 1.0.0, tokens 1.0.0
framework: react 19.3.1, react-dom 19.3.1
mismatch: @odere-pro/ui-components-kit-css is installed 2 times: 1.0.0, 1.1.0
facts: ../node_modules/@odere-pro/ui-components-kit-react/dist/facts/index.md
theme: 1 import (src/main.tsx:1)
theme from a layout component: none
page: index.html:2 lang "en", data-mode none, pre-paint script no, server render no
finding: @odere-pro/ui-components-kit-css is installed 2 times: 1.0.0, 1.1.0
facts: 1 finding
```

Exit code: 1.
