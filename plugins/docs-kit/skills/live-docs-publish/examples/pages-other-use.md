---
description: "Example run of the pages command for the skill live-docs-publish: a Pages workflow of another site."
tags: [example, docs-kit]
timestamp: 2026-12-30T04:00:00Z
---

# Example: `python3 -m ui_docs pages --root .`

A repository that already publishes another site to GitHub Pages. The skill stops at `PG-08`, changes nothing and asks the owner. A test makes the project from the fixture `docs-orders`, the files of the fixture `pages-other-use` and a `.git/config`. It runs this command in that folder and compares the output with this page.

```text
workflow: none found for the folder web
repository: store-orders, from .git/config
site: web, base /store-orders in web/astro.config.mjs
PG-08 .github/workflows/app.yml:1 the workflow deploys to GitHub Pages and does not name the folder web: stop and ask the owner
PG-07 web:1 the site has no 404 page
pages: 0 workflows, 2 findings, 0 checks not run
```

Exit code: 1.
