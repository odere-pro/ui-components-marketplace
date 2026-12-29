---
description: "Example run of the check command for the skill live-docs: the check of a site with 6 faults that need no commit."
tags: [example, docs-kit]
timestamp: 2026-12-29T18:00:00Z
---

# Example: `python3 -m ui_docs check --site tests/fixtures/docs-faults/web/dist --data tests/fixtures/docs-faults/web/src/data --base /store-orders`

The check of a site with faults. The site has a seventh fault: 1 page foot has an old commit. The command needs `--root` to find it, and the example has no commit. A test runs this command from the plugin folder and compares the output with this page.

```text
LD-33 docs/architecture/index.html:8 the page loads https://fonts.example.com/body.css from another host
LD-28 index.html:19 the result "Right totals" does not show its value 0.98 of results.json
LD-16 index.html:26 a command to copy has the part "<store>" to replace
LD-1 index.html:35 the page has the id "run" 2 times
LD-18 index.html:37 a second table has the name "Commands"
LD-29 index.html:42 the link docs/returns/#refunds has no target with that id
not checked: LD-30, because --root is not given
docs check: 3 pages, 6 findings, 1 check not run
```

Exit code: 1.
