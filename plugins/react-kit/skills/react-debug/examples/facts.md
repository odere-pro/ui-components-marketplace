---
description: "Example run of the facts command for the skill react-debug: a page that stays dark: the last finding is the cause."
tags: [example, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Example: `python3 -m ui_react.facts --root tests/fixtures/shop-faults`

A page that stays dark: the last finding is the cause. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: core 1.0.0, css 1.0.0, icons 1.0.0, markdown 1.0.0, react 1.0.0, tokens 1.0.0
framework: react 19.3.1, react-dom 19.3.1
mismatch: none
facts: ../node_modules/@odere-pro/ui-components-kit-react/dist/facts/index.md
theme: 2 imports (src/main.tsx:1, src/pages/Orders.tsx:1)
theme from a layout component: none
page: index.html:2 lang none, data-mode "dark", pre-paint script no, server render no
finding: the theme is imported 2 times: keep 1 import, in the file that starts the app
finding: index.html:2 has no lang on the html element
finding: index.html:2 has a fixed data-mode and the app has a ModeSwitch: remove the data-mode
facts: 3 findings
```

Exit code: 1.
