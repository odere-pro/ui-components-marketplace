---
description: "The fixed thread of a live docs site: the parts in order, what each part answers, and the sections for each kind of repository."
tags: [reference, docs-kit]
timestamp: 2026-12-29T23:30:00Z
---

# Thread

Bottom line: the home page holds 1 landing and 4 or 5 numbered parts in a fixed order. Only the sections differ between repositories.

## The parts

| Kind in the spec | Number | Title | What it answers |
|---|---|---|---|
| `landing` | none | the name of the project | What is it, in 1 sentence, and where do I start (2 to 4 start cards) |
| `idea` | 1 | free, for example "Idea and results" | Why does it exist, what does it do, what are the measured results |
| `how-it-works` | 2 | free, for example "How it works" | How do I install, run and use it |
| `architecture` | 3 | free, for example "Architecture" | How is it built, which parts, which decisions |
| `docs` | 4 | always "Documentation" | The reference: commands, API, MCP tools, configuration, documents |
| `faq` | 5, optional | always "FAQ" | Questions with an ID, an answer and its source |

The last part holds the frequently asked questions (FAQ). A project with no file of questions has no such part.

## The rules of the thread

> "I should be able to scroll trough all content, all sections, remove previous next buttons"

- Put the whole thread on the home page, in this order.
- Write no previous button and no next button. Make no page for 1 part.
- Make more content a section, or a document page for 1 Markdown document of the project.
- Add no 6th numbered part. The command `spec` refuses it with SP-03.
- Use the kind as the id of the part: `#idea`, `#how-it-works`, `#architecture`, `#docs`, `#faq`.
- Give each numbered part 1 section or more. The landing has cards and no section.
- Keep the titles "Documentation" and "FAQ". SP-04 finds another title.
- Give the landing 2 to 4 start cards, 1 for each kind of reader. Each card goes to a part or a section.

## The command line, the API and MCP

Always cover the command line, the API and the Model Context Protocol (MCP), and say what does not exist.

- Give each of the 3 ways a section, and write its id in the table `[covers]` of the spec.
- Write `"none"` for a way that the project does not have. SP-10 finds a way with no value.
- For `"none"`, write 1 sentence in the part `docs`. It says so, and it names what to use.

| Good | Bad |
|---|---|
| "This project has no MCP server. Use the command line or the API." | No word about MCP |
| A section "MCP tools" with 1 row for each tool | The tools only in the README |

## Sections for each kind of repository

Each table gives the usual sections of the parts 1 to 4. The block of a section is in brackets, and [blocks.md](blocks.md) has the closed list.

- Leave a section out when the project has no file that proves it. SP-06 finds a section with no source.
- The part `faq` is the same for each kind: 1 section with the block `questions`.
- [spec.md](spec.md) has the keys of a section.

### A service with an API

| Part | Sections |
|---|---|
| `idea` | The problem and the idea (`text`). The results of the last run (`result-tiles`) |
| `how-it-works` | Install and start the service (`steps-with-commands`). Send the first request (`steps-with-commands`) |
| `architecture` | The parts and the data flow (`diagram-with-a-key`). The decisions (`text`). The time budget (`budget-chart`) |
| `docs` | Commands (`command-reference`). Endpoints (`api-reference`). MCP tools (`data-table`) or `"none"`. Configuration (`data-table`). Documents (`document-list`) |

### A command line tool

| Part | Sections |
|---|---|
| `idea` | What the tool does, and for whom (`text`). The measured results (`result-tiles`) |
| `how-it-works` | Install (`steps-with-commands`). The first run and its output (`steps-with-commands`) |
| `architecture` | The steps of 1 run (`diagram-with-a-key`). The decisions (`text`) |
| `docs` | Commands and options (`command-reference`). Configuration and exit codes (`data-table`). Documents (`document-list`). The API and MCP: usually `"none"` |

### A library

| Part | Sections |
|---|---|
| `idea` | What the library gives, and what it does not do (`text`) |
| `how-it-works` | Install the package (`steps-with-commands`). The first use in code (`steps-with-commands`) |
| `architecture` | The modules and their imports (`diagram-with-a-key`). The decisions (`text`) |
| `docs` | The public functions or components (`data-table`). The commands of the repository (`command-reference`). Documents (`document-list`). The API and MCP: usually `"none"` |

A library frequently has no measured results. Then the part `idea` has no `result-tiles` section, and its text says so.

### An app

| Part | Sections |
|---|---|
| `idea` | What a user does with the app (`text`). The results of the last test run (`result-tiles`) |
| `how-it-works` | Run the app on your computer (`steps-with-commands`). The main tasks of a user (`text`) |
| `architecture` | The screens, the state and the server (`diagram-with-a-key`). The size or time budget (`budget-chart`). The decisions (`text`) |
| `docs` | Commands (`command-reference`). The API of the app (`api-reference`) or `"none"`. Settings (`data-table`). Documents (`document-list`) |

### A plugin marketplace

| Part | Sections |
|---|---|
| `idea` | What the plugins do for an agent (`text`). The counts of the plugins, the skills and the eval cases (`result-tiles`) |
| `how-it-works` | Add the marketplace and install a plugin (`steps-with-commands`). Start a skill with a request (`text`) |
| `architecture` | The parts of a plugin: skills, references and code (`diagram-with-a-key`). The decisions (`text`) |
| `docs` | The plugins and their skills (`data-table`). The commands of each plugin (`command-reference`). The MCP servers of the plugins (`data-table`) or `"none"`. Documents (`document-list`). The API: usually `"none"` |

### A data or model project

| Part | Sections |
|---|---|
| `idea` | The question and the answer (`text`). The results of the last eval run (`result-tiles`) |
| `how-it-works` | Get the data and run the eval (`steps-with-commands`) |
| `architecture` | The data flow and the model call (`diagram-with-a-key`). The time or cost budget (`budget-chart`). The decisions (`text`) |
| `docs` | Commands (`command-reference`). The cases of the data set (`data-table`). Each metric (`data-table`). Documents (`document-list`). The API and MCP: a section or `"none"` |

## The model site on the thread

The model site is the first live docs site that the owner accepted. It is the model of the look. This table maps its parts, as its home page has them, to the thread.

| Part of the model site | Its sections | Part of the thread |
|---|---|---|
| The landing area | The name, 1 sentence and 3 start cards for 3 kinds of reader | `landing` |
| 1. Idea and technical framing | The idea, the results as tiles, why this idea, how the prototype tests it | `idea` |
| 2. Run it and test it | Install, run | `how-it-works` |
| 3. Target architecture | The data flow, the patterns, the key decision, the latency budget, the pipeline | `architecture` |
| 4. Docs | The tests, the command line reference, the API reference, MCP, read more | `docs`, with the title "Documentation" |
| 5. FAQ | The questions of each kind of reader | `faq` |
| 6. Data set explorer | The cases, each eval metric | No part: 2 `data-table` sections of `idea` |

- Copy its section "MCP": it says that the project has no MCP server, and it names 2 other ways.
- Copy its table `#each-make-target`: a command copies from the first cell, and the row opens.
- Do not copy the title "Docs", the 6th part, or the `h1` in each part.
- Do not copy its local PartMenu, PartEnd and PageFoot, or its previous and next links.
