---
description: "Example run of the sources command for the skill live-docs: the sources of a small project."
tags: [example, docs-kit]
timestamp: 2026-12-29T18:00:00Z
---

# Example: `python3 -m ui_docs sources --root tests/fixtures/docs-orders`

The sources of a project with a Makefile, a command line, an API schema, results and documents. The project has no test result. A test runs this command from the plugin folder and compares the output with this page.

```text
readme: README.md, 7 lines
tasks: Makefile, 6 targets
tasks: web/package.json, 1 script
command line: pyproject.toml, 1 command
API schema: api/openapi.json, 5 paths with 6 operations
MCP server: none found
results: eval/results.json, 3 results
results: web/src/data/results.json, 3 results
test results: none found
decisions: none found
diagrams: none found
documents: ., 1 file
documents: docs, 2 files
app: web/package.json, astro with @odere-pro/ui-components-kit-astro
repository: none found
docs sources: 10 sources, 5 kinds with none
```

Exit code: 0.
