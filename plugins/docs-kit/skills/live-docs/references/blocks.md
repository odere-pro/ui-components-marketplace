---
description: "The closed list of blocks for a live docs site: the need, the components and the Storybook example of each block."
tags: [reference, docs-kit]
timestamp: 2026-12-30T03:40:00Z
---

# Blocks

Bottom line: a section of the spec names 1 block of this closed list. A block is a fixed set of components of the kit, and `blocks` compares the list with the installed facts.

## The list

| Block | Place | Need | Components | Example in the Storybook of the kit |
|---|---|---|---|---|
| `shell` | Page | The frame of each page: 2 side columns, the name, the part list, the progress, the search, the mode, the foot | Frame, Kicker, PartNav, Popover, ProgressBar, Toc, PartMenu, SearchDialog, Button, PageFoot, Link | Examples/Live docs |
| `landing` | Page | The first screen: the name, 1 sentence and 2 to 4 start cards | PageTitle, CardGrid, Card, Link | Examples/Live docs |
| `text` | Section | Text with a list and a warning | Part, Section, Markdown, Callout, List | None |
| `steps-with-commands` | Section | Steps that the reader does in order, each with a command to copy | Section, List, InlineCommand, CopyButton, Callout | Compositions/Content/Examples/Steps with commands |
| `result-tiles` | Section | 2 to 6 main numbers, each with its goal and a verdict | StatTiles, Badge | None |
| `diagram-with-a-key` | Section | A drawing, and a table that links each box to its section | Figure, Table, Link | Compositions/Content/Examples/Diagram with a key |
| `budget-chart` | Section | Measured values against a target, with the same numbers in a table | BarChart, Table | Compositions/Data/Examples/Budget chart |
| `command-reference` | Section | Each command of the project in a table with a filter, and a copy control in the first cell | FilterBar, Table, InlineCommand | Compositions/Data/Examples/Command reference |
| `api-reference` | Section | The endpoints, 1 call with its real answer, and the status codes | Table, Badge, CopyButton, Callout | Compositions/Data/Examples/API reference |
| `data-table` | Section | Rows of data with a filter, and a note that opens under a row | FilterBar, Table | Examples/Live docs |
| `questions` | Section | Questions with an ID, an answer and its source, with a filter | FilterBar, Section, Link | Compositions/Content/Examples/Questions |
| `document-list` | Section | The documents of the project as links to their pages | List, Link | Examples/Live docs |
| `document-page` | Page | The page of 1 document, with the list of all documents | Frame, AppNav, Breadcrumbs, Markdown, Toc, PageFoot | Examples/Live docs |

- A page block is for a whole page. A section block is the value of `block` in a `[[part.section]]` of the spec.
- The names of the components are equal in the 3 libraries. This file holds no prop: read the facts file of each component.
- The Kicker of the shell is the name of the site in the left column. The Popover holds the part list of the bar at a narrow width.
- The Button of the shell is the mode control and the search button. [layout.md](layout.md#the-mode-button) says why it is not the ModeSwitch.
- The thread has no previous and no next link, so the PartEnd is no block. A PartEnd with only a link to the source is right.
- If the installed facts have a pattern for live docs, that pattern wins over this list. `blocks` prints which of the 2 applies.
- A test compares this table with the list in the code.

## When to use another block

| The need | Not this block | Use this block |
|---|---|---|
| Commands in the order that the reader does them | `command-reference` | `steps-with-commands` |
| All commands of the project, to find 1 of them | `steps-with-commands` | `command-reference` |
| 2 to 6 main numbers | `data-table` | `result-tiles` |
| More than 6 results, or results with a note | `result-tiles` | `data-table` |
| Measured values against a target | `result-tiles` | `budget-chart` |
| The endpoints of an API | `data-table` | `api-reference` |
| A drawing | `text` with a picture | `diagram-with-a-key` |
| Questions and their answers | `text` | `questions` |
| A document of more than 450 words | `text` | `document-list`, and a `document-page` for the document |

[choose-a-block.md](choose-a-block.md) has the good and the bad choice of a component in a block.

## How a block joins the page

| Block | The join | What finds a fault |
|---|---|---|
| `shell` | 1 on each page. [layout.md](layout.md) has the numbers, the left column, the foot and the search | SH-01 to SH-04, SH-08, SH-09, SH-11, SH-14 |
| `landing` | Before part 1, with the only `h1`. It has 2 to 4 start cards, and each card goes to a part or a section | SP-08, SH-05 |
| A section block | In 1 Section of a Part. The Section and its Toc entry have the same number, such as "1.1" | SH-02, SH-04 |
| `steps-with-commands` | Each code block is in a CopyButton | SH-12 |
| `command-reference` | An InlineCommand in the first cell of each row. A press on the row still opens its note | SH-10 |
| `diagram-with-a-key` | Each row of the key links to a section of the page | LD-29 for a link with no target |
| `questions` | Each question has an ID and the file that proves its answer | SP-09 |
| `document-list` | Each link goes to a `document-page` | LD-29 |
| `document-page` | A page of its own, with the same Frame and a PageFoot. No part of the thread is on it | SH-06, SH-08 |
