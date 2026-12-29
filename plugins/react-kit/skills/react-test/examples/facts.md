---
description: "Example run of the facts command for the skill react-test: the setup before the tests."
tags: [example, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Example: `python3 -m ui_react.facts --root tests/fixtures/shop-clean`

The setup before the tests. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: core 1.0.0, css 1.0.0, icons 1.0.0, markdown 1.0.0, react 1.0.0, tokens 1.0.0
framework: react 19.3.1, react-dom 19.3.1
mismatch: none
facts: ../node_modules/@odere-pro/ui-components-kit-react/dist/facts/index.md
theme: 0 imports
theme from a layout component: Frame in src/App.tsx:36
page: index.html:2 lang "en", data-mode none, pre-paint script yes, server render no
facts: 0 findings
```

Exit code: 0.
