---
description: "The parts of a docs site with their components, the widths, the keys and the 40 checks with who runs each one."
tags: [reference, astro-kit]
timestamp: 2026-12-29T18:00:00Z
---

# The parts of the site

Bottom line: a docs site has 1 home page with up to 6 parts, and 1 page for each document. All pages share 1 layout. With more than 6 parts, give each part its own page.

This page gives the component of each part by name only. Read its facts file for the props, the "Needs" and the "Mistakes". If the installed facts have a pattern for live docs, that pattern wins.

## The readers

| Reader | First question | Part |
|---|---|---|
| Decides about the project | What does it do, and does it work? | Idea and results |
| Runs or tests it | Which commands do I type? | Run it and test it |
| Changes it | How is it built, and why? | Architecture |
| Calls it from other code | Which commands and endpoints exist? | Reference |
| Doubts a claim | What does the data say? | Questions, and Data |

Leave out a part when the project has no facts for it.

## The parts

| ID | Part | Component |
|---|---|---|
| P-1 | Link to the main text, the first control | Frame, through the DocLayout |
| P-2 | Name of the project and 1 line about its state | Link and text in the left column |
| P-3, P-28 | Search button and search window | SearchDialog |
| P-4 | List of the parts | PartNav |
| P-5 | Reading progress | ProgressBar |
| P-6 | Outside links and the mode | Link, ModeSwitch |
| P-7 | Controls of the side columns | DocLayout |
| P-8 | Start area with the `h1` and 1 sentence | DocLayout, Lead |
| P-9 | 1 card for each kind of reader | CardGrid, Card, Link |
| P-10, P-12 | Title of a part and of a section | Part, Section |
| P-11 | List of the sections on a small screen | PartMenu |
| P-13 | Results with their goals | StatTiles |
| P-14 | Text and warnings | Markdown, Callout, List |
| P-15, P-16 | Code block, and a command in a sentence | CopyButton, InlineCommand |
| P-17 to P-19 | Table, its filter, and the note of a row | Table or DataTable, FilterBar |
| P-20, P-21 | Diagram and its table | Figure, Table |
| P-22 | Measured values against a target | BarChart or BulletChart, with a Table |
| P-23 | Endpoints, 1 call and the status codes | Table, CopyButton, Badge |
| P-24 | Questions with an ID, an answer and a source | FilterBar with a list, Section |
| P-25 | Links to the part before and after | PartEnd |
| P-26 | Commit, date and link to the top | PageFoot |
| P-27 | List of the sections at the side | Toc |
| P-29 | Page of 1 document | DocLayout, AppNav, Markdown |

## The widths

| Width | What the page shows |
|---|---|
| 1266 px or more | 3 columns. The list of the sections is at the side |
| Less than 1266 px | No right column. Each part has its own list of the sections |
| 375 px | The top bar is 120 px high or less, and the list of the parts shows the current part |
| 320 px | No scroll to the side. Only a table, a code block and a drawing scroll in their own box |

- A page with the sections in 2 lists must show 1 of them at each width. The facts of the PartMenu say how.
- A line of text has 672 px or less. The document page pattern gives the variable for it. Tables, code and drawings take the full column.

## The keys

| Key | Where | What it does |
|---|---|---|
| Tab | Page | Link to the main text, left column, main column, right column |
| Command+K or Control+K | Page | Opens the search |
| Arrow keys | Search, and a scroll box | Move the mark, or scroll the box |
| Enter, Space | Button, chip, row button | The action of the control |
| Escape | Search, large drawing, note of a row | Closes it and gives the focus back |

## The checks

| Who | Check |
|---|---|
| `docs check` | LD-1 1 `h1`, 1 `main`, a title, a description and no `id` 2 times. LD-16 no command with a part to replace. LD-18 each table and scroll box has its own name. LD-28 each result shows the value of its file. LD-29 each link has a target. LD-30 the commit is right. LD-33 no other host and nothing inline. LD-34 30 KB of scripts or less |
| A browser test, the page | LD-2 no serious fault of axe in both modes. LD-3 no scroll to the side at 1440, 1280, 800, 375 and 320 px. LD-4 the first Tab shows the link to the main text. LD-31 the mode stays after a reload. LD-32 the text shows with no script. LD-35 print hides the controls. LD-37 each document page has the search, the mode, the foot and a link home. LD-38 the top bar at 375 px. LD-39 each control has 24 by 24 px |
| A browser test, the lists | LD-5 and LD-6 the list marks the current part and shows it. LD-7 no part is current at the top. LD-8 the side list has the sections of the current part. LD-9 the small screen has them in the part |
| A browser test, the search | LD-10 the keys open and close it. LD-11 a title, a command and a question ID come first. LD-12 it works with the left column closed. LD-13 a result shows its hidden row |
| A browser test, the controls | LD-14 the columns keep their width. LD-15 and LD-17 copy gives the exact text, and says so when it fails. LD-19 a chip shows its rows. LD-20 and LD-21 the note of a row opens, closes and has an address. LD-22 the large drawing opens and closes |
| A test of the data | LD-23 each link of a diagram table has a section. LD-24 each number of a chart is in its table. LD-25 the endpoint table has each path of the schema. LD-26 each call gives its real answer. LD-27 each command exists. LD-36 a wrong file stops the build. LD-40 no personal data and no secret |
| A person | 1 picture of each part, in both modes, at 1440 and 375 px. The first sentence of each part |

`docs check` does not run a script, so it cannot see a request that a script sends. A browser test looks at the requests for LD-33.
