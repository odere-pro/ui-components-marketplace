---
description: "Example run of the audit command for the skill astro-debug: a build that stops at a prop: the code AK-08 names it."
tags: [example, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# Example: `python3 -m ui_astro.audit --root tests/fixtures/shop-faults --file src/pages/index.astro`

A build that stops at a prop: the code AK-08 names it. A test runs this command from the plugin folder and compares the output with this page.

```text
checked with the facts of @odere-pro/ui-components-kit-astro 0.5.0
AK-05 src/pages/index.astro:11 <h3> gives an h3 after an h1
AK-01 src/pages/index.astro:12 <table> is plain HTML: use Table or DataTable
AK-01 src/pages/index.astro:14 <button> is plain HTML: use Button
AK-01 src/pages/index.astro:17 <input> is plain HTML: use Field
AK-07 src/pages/index.astro:19 <Button> is a second seal: line 18 has the first
AK-08 src/pages/index.astro:19 <Button> has variant 'primary': use one of plain, chip
AK-02 src/pages/index.astro:24 color has the colour #cccccc: use a --ui-color- variable
AK-03 src/pages/index.astro:25 padding has the size 12px: use a --ui-space- variable
AK-04 src/pages/index.astro:28 a style for ui-button: change a --ui- variable instead
audit: 1 file, 9 findings, 0 not read
```

Exit code: 1.
