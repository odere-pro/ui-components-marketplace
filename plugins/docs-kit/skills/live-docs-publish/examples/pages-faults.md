---
description: "Example run of the pages command for the skill live-docs-publish: a workflow with 8 faults."
tags: [example, docs-kit]
timestamp: 2026-12-30T04:00:00Z
---

# Example: `python3 -m ui_docs pages --root .`

A project with the faults of an earlier session. The workflow has no check on a pull request, write rights for the whole workflow and actions with no pin. The site has a wrong sub-folder and no 404 page. A test makes the project from the fixture `docs-orders`, the files of the fixture `pages-faults` and a `.git/config`. It runs this command in that folder and compares the output with this page.

```text
workflow: .github/workflows/pages.yml
repository: store-orders, from .git/config
site: web, base /orders in web/astro.config.mjs
PG-02 .github/workflows/pages.yml:3 the workflow does not run on a pull request, so a change has no check before the merge
PG-04 .github/workflows/pages.yml:6 the whole workflow has pages: write and id-token: write: give them to the deploy job only
PG-03 .github/workflows/pages.yml:12 the job deploy can deploy from a branch that is not main
PG-04 .github/workflows/pages.yml:12 the job deploy has no pages: write and no id-token: write of its own
PG-05 .github/workflows/pages.yml:15 the action actions/checkout@v4 has no pin on a full commit
PG-05 .github/workflows/pages.yml:21 the action actions/deploy-pages@v4 has no pin on a full commit
PG-07 web:1 the site has no 404 page
PG-06 web/astro.config.mjs:4 the base is /orders, and the repository is store-orders: the sub-folder is /store-orders
pages: 1 workflow, 8 findings, 0 checks not run
```

Exit code: 1.
