---
description: "Example run of the pages command for the skill live-docs-publish: a project that is ready for GitHub Pages."
tags: [example, docs-kit]
timestamp: 2026-12-30T04:00:00Z
---

# Example: `python3 -m ui_docs pages --root .`

A project that is ready: 1 workflow for the site, the right sub-folder and a 404 page. A test makes the project from the fixture `docs-orders`, the files of the fixture `pages-ready` and a `.git/config`. It runs this command in that folder and compares the output with this page.

```text
workflow: .github/workflows/pages.yml
repository: store-orders, from .git/config
site: web, base /store-orders in web/astro.config.mjs
pages: 1 workflow, 0 findings, 0 checks not run
```

Exit code: 0.

## What is still open

- The command reads files only. Read the Pages setting of the repository with `gh` before the 1 question.
- The pins of the fixture are not real commits. Read the commit of each action tag with `gh`.
