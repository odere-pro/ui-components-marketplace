---
description: "Example run of the audit command for the skill react-review: the review of an app with 11 faults."
tags: [example, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Example: `python3 -m ui_react.audit --root tests/fixtures/shop-faults`

The review of an app with 11 faults. A test runs this command from the plugin folder and compares the output with this page.

```text
checked with the facts of @odere-pro/ui-components-kit-react 1.0.0
RK-02 src/pages/Orders.css:2 color has the colour #cccccc: use a --ui-color- variable
RK-03 src/pages/Orders.css:3 padding has the size 12px: use a --ui-space- variable
RK-04 src/pages/Orders.css:6 a style for ui-button: change a --ui- variable instead
RK-05 src/pages/Orders.tsx:13 <h3> gives an h3 after an h1
RK-01 src/pages/Orders.tsx:14 <table> is plain HTML: use Table or DataTable
RK-01 src/pages/Orders.tsx:20 <button> is plain HTML: use Button
RK-01 src/pages/Orders.tsx:26 <input> is plain HTML: use Field
RK-06 src/pages/Orders.tsx:26 <input> has no label
RK-07 src/pages/Orders.tsx:28 <Button> is a second seal: line 27 has the first
RK-08 src/pages/Orders.tsx:28 <Button> has variant 'primary': use one of plain, chip
RK-13 src/pages/Orders.tsx:29 <Dialog> has onconfirm, and it never runs: write onConfirm
audit: 5 files, 11 findings, 0 not read
```

Exit code: 1.
