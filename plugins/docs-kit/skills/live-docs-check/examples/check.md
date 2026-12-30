---
description: "Example run of the check command for the skill live-docs-check: a site with 7 faults of facts."
tags: [example, docs-kit]
timestamp: 2026-12-30T04:00:00Z
---

# Example: `python3 -m ui_docs check --site tests/fixtures/docs-faults/web/dist --spec tests/fixtures/docs-faults/web/live-docs.toml --data tests/fixtures/docs-faults/web/src/data --base /store-orders`

The check of a site with 7 faults of facts and a right shape. The command needs `--root` to find the seventh fault, an old commit in a page foot, and the example has no commit. A test runs this command from the plugin folder and compares the output with this page.

```text
LD-33 docs/architecture/index.html:11 the page loads https://fonts.example.com/body.css from another host
LD-28 index.html:79 the result "Right totals" does not show its value 0.98 of results.json
LD-1 index.html:104 the page has the id "run" 2 times
LD-16 index.html:108 a command to copy has the part "<store>" to replace
LD-18 index.html:199 a second scroll box has the name "Commands"
LD-18 index.html:200 a second table has the name "Commands"
LD-29 index.html:234 the link docs/returns/#refunds has no target with that id
not checked: LD-30, because --root is not given
docs check: 3 pages, 7 findings, 1 check not run
```

Exit code: 1.

## How to read it

- Each line of a finding has the code, the page, the line and the fact.
- The site has no `SH` line, so its shape is right.
- The line `not checked` is not a pass. Name it in the report.
