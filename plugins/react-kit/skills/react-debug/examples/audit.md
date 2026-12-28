---
description: "Example run of the audit command for the skill react-debug: a question that does nothing: the code RK-13 names its event."
tags: [example, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Example: `python3 -m ui_react.audit --root tests/fixtures/shop-faults --file src/pages/Orders.tsx`

A question that does nothing: the code RK-13 names its event. A test runs this command from the plugin folder and compares the output with this page.

```text
checked with the facts of @odere-pro/ui-components-kit-react 0.6.0
RK-05 src/pages/Orders.tsx:13 <h3> gives an h3 after an h1
RK-01 src/pages/Orders.tsx:14 <table> is plain HTML: use Table or DataTable
RK-01 src/pages/Orders.tsx:20 <button> is plain HTML: use Button
RK-01 src/pages/Orders.tsx:26 <input> is plain HTML: use Field
RK-06 src/pages/Orders.tsx:26 <input> has no label
RK-07 src/pages/Orders.tsx:28 <Button> is a second seal: line 27 has the first
RK-08 src/pages/Orders.tsx:28 <Button> has variant 'primary': use one of plain, chip
RK-13 src/pages/Orders.tsx:29 <Dialog> has onconfirm, and it never runs: write onConfirm
audit: 1 file, 8 findings, 0 not read
```

Exit code: 1.
