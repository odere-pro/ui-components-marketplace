---
description: "Example run of the spec command for the skill live-docs: a right spec file."
tags: [example, docs-kit]
timestamp: 2026-12-30T03:50:00Z
---

# Example: `python3 -m ui_docs spec --file tests/fixtures/docs-orders/web/live-docs.toml --root tests/fixtures/docs-orders`

A right spec file for a service with an API and no server of the Model Context Protocol (MCP). It has 2 outside links, so `spec` prints no note. A test runs this command from the plugin folder and compares the output with this page.

```text
spec: 5 numbered parts, 8 sections, 0 findings, 0 notes
```

Exit code: 0.

## The spec file

```toml
framework = "astro"
name = "Store orders"
lead = "Store orders adds up each open order of a store."

[covers]
command-line = "commands"
api = "endpoints"
mcp = "none"

[[link]]
label = "Code"
href = "https://github.com/example/store-orders"

[[link]]
label = "Owner"
href = "https://example.com/owner"

[[part]]
kind = "landing"
title = "Store orders"

[[part.card]]
title = "I want to run it"
text = "Install the service and print the open orders."
target = "how-it-works"

[[part.card]]
title = "I want the numbers"
text = "See each result of the last run."
target = "results"

[[part]]
kind = "idea"
title = "Idea and results"

[[part.section]]
title = "What the service does"
id = "jobs"
block = "text"
source = "README.md"

[[part.section]]
title = "The results of the last run"
id = "results"
block = "result-tiles"
source = "eval/results.json"
accept = ["Each tile reads eval/results.json, and no number is in a page file"]

[[part]]
kind = "how-it-works"
title = "How it works"

[[part.section]]
title = "Run it"
id = "run"
block = "steps-with-commands"
source = "Makefile"

[[part]]
kind = "architecture"
title = "Architecture"

[[part.section]]
title = "The parts of the service"
id = "parts"
block = "text"
source = "docs/architecture.md"

[[part]]
kind = "docs"
title = "Documentation"

[[part.section]]
title = "Commands"
block = "command-reference"
source = "Makefile"
accept = ["Each target has 1 row, and a press on its command copies it"]

[[part.section]]
title = "Endpoints"
block = "api-reference"
source = "api/openapi.json"

[[part.section]]
title = "Documents"
block = "document-list"
source = "docs"

[[part]]
kind = "faq"
title = "FAQ"

[[part.section]]
title = "Questions"
block = "questions"
source = "docs/questions.json"
```

## Why it is right

- The kinds are in the order of the thread, and the parts `docs` and `faq` have their fixed titles.
- Each section names 1 block of the closed list and the file that proves it.
- The table `covers` says where the command line and the API are, and that the project has no MCP server.
- Each acceptance line gives a case that a test can prove.
