---
description: "Example run of the facts command for the skill astro-setup: the same app after the setup."
tags: [example, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# Example: `python3 -m ui_astro.facts --root tests/fixtures/shop-clean`

The same app after the setup. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: astro 0.4.0, core 0.4.0, css 0.4.0, icons 0.4.0, markdown 0.4.0, tokens 0.4.0
framework: astro 7.5.2
mismatch: none
facts: ../node_modules/@odere-pro/ui-components-kit-astro/dist/facts/index.md
theme: 0 imports
theme from a layout component: Frame in src/layouts/App.astro:25
page: src/layouts/App.astro:17 lang "en", data-mode none, pre-paint script yes
facts: 0 findings
```

Exit code: 0.
