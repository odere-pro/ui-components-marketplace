---
description: "Example run of the docs command for the skill astro-docs: the sources of a small project."
tags: [example, astro-kit]
timestamp: 2026-12-29T18:00:00Z
---

# Example: `python3 -m ui_astro.docs sources --root tests/fixtures/docs-orders`

The sources of a project with a Makefile, a command line, an API schema, results and documents. The project has no test result. A test runs this command from the plugin folder and compares the output with this page.

```text
tasks: Makefile, 6 targets
tasks: web/package.json, 1 script
command line: pyproject.toml, 1 command
API schema: api/openapi.json, 5 paths with 6 operations
results: eval/results.json, 3 results
results: web/src/data/results.json, 3 results
test results: none found
documents: ., 1 file
documents: docs, 2 files
docs sources: 8 sources, 1 kind with none
```

Exit code: 0.
