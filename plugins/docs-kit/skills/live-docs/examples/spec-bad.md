---
description: "Example run of the spec command for the skill live-docs: a spec file with 12 faults and 2 notes."
tags: [example, docs-kit]
timestamp: 2026-12-30T03:50:00Z
---

# Example: `python3 -m ui_docs spec --file tests/fixtures/spec-faults/live-docs.toml --root tests/fixtures/docs-orders`

A spec file with the faults of an earlier session. It has a wrong order, a kind that is not in the thread, 2 wrong titles and a fact 2 times. A test runs this command from the plugin folder and compares the output with this page.

```text
SP-03 live-docs.toml:1 the parts are not in the order of the thread: landing, idea, how-it-works, architecture, docs, faq
SP-10 live-docs.toml:1 "api" of the table "covers" names "endpoints", which is no section
SP-10 live-docs.toml:1 the table "covers" has no "mcp": give the id of its section, or "none"
SP-08 live-docs.toml:13 the landing has 1 card, and it needs 2 to 4
SP-08 live-docs.toml:17 the card "I want to run it" goes to "install", which is no part and no section
SP-07 live-docs.toml:32 the block result-tiles with the source eval/results.json is also at line 26: show a fact 1 time, and link to it
SP-05 live-docs.toml:41 the block "tabs" is not a block of a section: api-reference, budget-chart, command-reference, data-table, diagram-with-a-key, document-list, questions, result-tiles, steps-with-commands, text
SP-06 live-docs.toml:50 the source docs/run.md is not in the project
SP-03 live-docs.toml:55 the kind "privacy" is not in the thread: landing, idea, how-it-works, architecture, docs, faq
SP-04 live-docs.toml:64 the part "docs" has the title "Reference", and its title is "Documentation"
SP-03 live-docs.toml:74 the spec has 6 numbered parts, and the thread has 5 or less: make the content a section or a document page
SP-04 live-docs.toml:74 the part "faq" has the title "Questions", and its title is "FAQ"
note: the only outside link is the repository. Ask the owner for the other links of the left column
note: live-docs.toml:68 the acceptance line has the word "should". Give the case and its value
spec: 6 numbered parts, 7 sections, 12 findings, 2 notes
```

Exit code: 1.

## The spec file

```toml
framework = "astro"
name = "Store orders"
lead = "Store orders adds up each open order of a store."

[covers]
command-line = "commands"
api = "endpoints"

[[link]]
label = "Code"
href = "https://github.com/example/store-orders"

[[part]]
kind = "landing"
title = "Store orders"

[[part.card]]
title = "I want to run it"
text = "Install the service and print the open orders."
target = "install"

[[part]]
kind = "idea"
title = "Idea and results"

[[part.section]]
title = "The results of the last run"
id = "results"
block = "result-tiles"
source = "eval/results.json"

[[part.section]]
title = "The numbers again"
block = "result-tiles"
source = "eval/results.json"

[[part]]
kind = "architecture"
title = "Architecture"

[[part.section]]
title = "The parts of the service"
block = "tabs"
source = "docs/architecture.md"

[[part]]
kind = "how-it-works"
title = "How it works"

[[part.section]]
title = "Run it"
block = "steps-with-commands"
source = "docs/run.md"

[[part]]
kind = "privacy"
title = "Privacy"

[[part.section]]
title = "The data"
block = "text"
source = "README.md"

[[part]]
kind = "docs"
title = "Reference"

[[part.section]]
title = "Commands"
block = "command-reference"
source = "Makefile"
accept = ["The ID column should be on one line"]

[[part]]
kind = "faq"
title = "Questions"

[[part.section]]
title = "Questions"
block = "questions"
source = "docs/questions.json"
```

## How to correct it

- Put the parts in the order of the thread, and make the content of `privacy` a section or a document page.
- Write the fixed titles of the parts `docs` and `faq`.
- Give the landing 2 to 4 cards, each with a part kind or a section id as its target.
- Keep 1 section for the results, and pick a block of the closed list for the parts of the service.
- Write the acceptance line as a case: "A cell of 32 characters has 1 line, and a cell of 33 wraps".
- Ask the owner for the other outside links in the 1 summary.
