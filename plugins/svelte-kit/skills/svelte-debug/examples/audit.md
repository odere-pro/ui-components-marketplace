---
description: "Example run of the audit command for the skill svelte-debug: a question that does nothing: the code SV-13 names its event."
tags: [example, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Example: `python3 -m ui_svelte.audit --root tests/fixtures/shop-faults --file src/routes/+page.svelte`

A question that does nothing: the code SV-13 names its event. A test runs this command from the plugin folder and compares the output with this page.

```text
checked with the facts of @odere-pro/ui-components-kit-svelte 0.4.0
SV-05 src/routes/+page.svelte:11 <h3> gives an h3 after an h1
SV-01 src/routes/+page.svelte:12 <table> is plain HTML: use Table or DataTable
SV-01 src/routes/+page.svelte:15 <button> is plain HTML: use Button
SV-01 src/routes/+page.svelte:19 <input> is plain HTML: use Field
SV-06 src/routes/+page.svelte:19 <input> has no label
SV-07 src/routes/+page.svelte:21 <Button> is a second seal: line 20 has the first
SV-08 src/routes/+page.svelte:21 <Button> has variant 'primary': use one of plain, chip
SV-13 src/routes/+page.svelte:22 <Dialog> has on:confirm, and it never runs: write onconfirm
SV-02 src/routes/+page.svelte:32 color has the colour #cccccc: use a --ui-color- variable
SV-03 src/routes/+page.svelte:33 padding has the size 12px: use a --ui-space- variable
SV-04 src/routes/+page.svelte:36 a style for ui-button: change a --ui- variable instead
audit: 1 file, 11 findings, 0 not read
```

Exit code: 1.
