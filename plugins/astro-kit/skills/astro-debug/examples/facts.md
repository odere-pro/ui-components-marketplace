---
description: "Example run of the facts command for the skill astro-debug: a page that stays dark: the last finding is the cause."
tags: [example, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# Example: `python3 -m ui_astro.facts --root tests/fixtures/shop-faults`

A page that stays dark: the last finding is the cause. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: astro 0.5.0, core 0.5.0, css 0.5.0, icons 0.5.0, markdown 0.5.0, tokens 0.5.0
framework: astro 7.5.2
mismatch: none
facts: ../node_modules/@odere-pro/ui-components-kit-astro/dist/facts/index.md
theme: 2 imports (src/layouts/App.astro:2, src/pages/index.astro:2)
theme from a layout component: none
page: src/layouts/App.astro:8 lang none, data-mode "dark", pre-paint script no
finding: the theme is imported 2 times: keep 1 import, in the layout
finding: src/layouts/App.astro:8 has no lang on the html element
finding: src/layouts/App.astro:8 has a fixed data-mode and the app has a ModeSwitch: remove the data-mode
facts: 3 findings
```

Exit code: 1.
