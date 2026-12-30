---
description: "The spec file of a live docs site: its keys, 1 complete example, the codes of the command spec, and good acceptance lines."
tags: [reference, docs-kit]
timestamp: 2026-12-29T23:30:00Z
---

# Spec

Bottom line: `live-docs.toml` holds the thread of 1 site, and the owner directs the build with it. Write it from the sources, and run `spec` until it prints 0 findings.

## The file

- The file is in the folder of the site. The default folder is `site/`, and an app that exists wins.
- Write the file in one shot from the sources. The owner can edit it and say "build".
- Run the command `spec` with `--file <live-docs.toml>` and `--root <project>`. It exits with 0 for no finding and 1 for a finding.

## The keys

| Key | Value | Needed |
|---|---|---|
| `framework` | `"astro"`, `"svelte"` or `"react"` | Yes |
| `name` | The name of the project | Yes |
| `lead` | 1 sentence that says what the project is | Yes |
| `[covers]`: `command-line`, `api`, `mcp` | For each of the 3 keys, the id of its section, or `"none"` | Yes |
| `[[link]]`: `label`, `href` | 1 outside link of the left column | No, but `spec` prints a note |
| `[[part]]`: `kind` | `landing`, `idea`, `how-it-works`, `architecture`, `docs` or `faq`, in this order | Yes. `faq` can be absent |
| `[[part]]`: `title` | Free, but "Documentation" for `docs` and "FAQ" for `faq` | Yes |
| `[[part.card]]`: `title`, `text`, `target` | 1 start card of the landing. `target` is a part kind or a section id | 2 to 4 cards |
| `[[part.section]]`: `title` | The title of the section | Yes |
| `[[part.section]]`: `id` | The id on the page. The default is the slug of the title | No |
| `[[part.section]]`: `block` | 1 section block of the closed list in [blocks.md](blocks.md) | Yes |
| `[[part.section]]`: `source` | The file of the project that proves the section | Yes |
| `[[part.section]]`: `accept` | A list of acceptance lines | No |

[thread.md](thread.md) says what each kind answers and which sections a repository gets.

## A complete example

The example project is "Store orders", a service with a command line and an API. It has no Model Context Protocol (MCP) server.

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
label = "Author"
href = "https://example.com/author"

[[part]]
kind = "landing"
title = "Store orders"
[[part.card]]
title = "I want to run it"
text = "Install the service and print the open orders."
target = "how-it-works"
[[part.card]]
title = "I want to call it"
text = "Read each endpoint and 1 real answer."
target = "endpoints"

[[part]]
kind = "idea"
title = "Idea and results"
[[part.section]]
title = "Why it exists"
block = "text"
source = "README.md"
[[part.section]]
title = "The results of the last run"
id = "results"
block = "result-tiles"
source = "eval/results.json"
accept = ["Each tile reads eval/results.json"]

[[part]]
kind = "how-it-works"
title = "How it works"
[[part.section]]
title = "Install and run"
block = "steps-with-commands"
source = "docs/usage.md"

[[part]]
kind = "architecture"
title = "Architecture"
[[part.section]]
title = "The parts"
block = "diagram-with-a-key"
source = "docs/diagrams/parts.svg"

[[part]]
kind = "docs"
title = "Documentation"
[[part.section]]
title = "Commands"
block = "command-reference"
source = "Makefile"
accept = ["Each row copies its command from the first cell, and the row opens"]
[[part.section]]
title = "Endpoints"
block = "api-reference"
source = "docs/openapi.json"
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

## The codes of `spec`

| Code | What it finds | Fix |
|---|---|---|
| SP-01 | An unknown key, a wrong type, no `framework`, `name` or `lead` | Use only the keys of the table above. Give each of the 3 top keys a text |
| SP-02 | A framework that is not astro, svelte or react | Write the library of the app that exists. With no app, write `astro` |
| SP-03 | A kind that is not in the thread, a kind 2 times, a missing kind (faq can be absent), a wrong order, a 6th numbered part | Keep the kinds and the order of the thread. Make other content a section or a document page |
| SP-04 | The part `docs` without the title "Documentation", the part `faq` without the title "FAQ", a part with no title | Write the fixed title. Give each other part a title |
| SP-05 | A section in the landing, a numbered part with no section, a block that is not in the closed list | Move the section to a numbered part. Give each numbered part 1 section. Pick a section block of the list |
| SP-06 | A section with no `source`, or a source file that is not in the project | Name the file that proves the section, from the root of the project. With no such file, remove the section |
| SP-07 | The same block with the same source 2 times (a fact 2 times) | Keep 1 section, and link to it from the other place |
| SP-08 | The landing does not have 2 to 4 cards, or a card goes to no part and no section | Write 2 to 4 cards. Set each `target` to a part kind or a section id |
| SP-09 | A `questions` source that is not a JSON list, or a question with no `source` | Write the file as a JSON list. Give each question the file that proves its answer |
| SP-10 | `[covers]` does not say where the command line, the API and MCP are, or "none" | Give each of the 3 keys the id of a section, or `"none"` |
| SP-11 | A section id 2 times, or equal to the id of a part | Set another `id` on 1 of the sections. Use no kind as the id of a section |
| note | No outside link, or only the repository link. A vague word in an acceptance line | Ask the owner for the links in the 1 summary, and name the gap in the report. Write the case and its value |

## Acceptance lines

A line gives the case and its value.

- The case is the width, the state or the input. The value is a number, a text or a file that a test can read.
- Give the short case, the long case and the widths when a rule has a limit.
- Write no word such as `should`, `better` or `shorter`. It names a wish, and no test can read it.

| Topic | Bad | Good |
|---|---|---|
| Cell width | "ID column should fix id in one line" | "A body cell of 32 characters has 1 line. A cell of 33 characters wraps. A long cell is 144 px or more" |
| Copy | "Copy button on every code block" | "The button is inside the block and covers no code, also after a failed copy" |
| Side columns | "sidebars can be shorter" | "In a column of 277 px, each item has 1 line, its full name for a screen reader and a focus ring that nothing cuts" |
| Focus | "remove the outline" | "After a press and a drag of an edge, the computed outline is none. After an arrow key, it is the focus ring" |
| Phone | Notes "from the CSS only" | "At 320 px, each of 7 bars has its number, and no number covers another one" |
| Finding of a review | "improve the FAQ" | A row with what was seen, why it matters, the fix and the file |
| Facts | "The totals are right in 98% of the cases" in Markdown | "The tile reads `results.json`" |
