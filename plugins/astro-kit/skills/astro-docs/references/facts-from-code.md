---
description: "How to export each kind of fact of a project to a data file, for the skill astro-docs."
tags: [reference, astro-kit]
timestamp: 2026-12-29T18:00:00Z
---

# Facts from the code

Bottom line: 1 command of the project writes each data file, and the build stops when a file is wrong. No page holds a number, a command or a path of its own.

## The rules of an export

1. Write the export in the language of the project, next to its other scripts. Add it to the task runner.
2. Read the fact at its source: the parser, the schema or the result file. Do not read it from a document.
3. Write the rows in a fixed order, and write no time of the run. 2 runs then give equal files.
4. Write the files to 1 folder of the app, such as `web/src/data/`.
5. Load each file with a strict schema, for example a content collection of Astro with `z.strictObject`. An unknown key must stop the build.
6. If a file is missing, stop the build with the name of the file. Do not show an empty part.
7. Run the export before each build of the site, also when only the code changed.

## The data files

The names are examples. `docs check` reads only `results.json`: a list of results with `name` and `value`, alone or as 1 value of an object.

| File | What it holds | Source | Needed |
|---|---|---|---|
| `site.json` | The name, 1 line about the state, the description, the outside links | A person | Yes |
| The text of the parts | 1 Markdown file for each part, with its order and its title | A person | Yes |
| `results.json` | Each result: name, value, goal, verdict and source | The evaluation run | Yes |
| `commands.json` | Each command: name, group and what it does | The task runner | Yes |
| `cli.json` | Each option of the command line | The parser of the command line | If a command line exists |
| `openapi.json` | The endpoints, the types and the status codes | The code of the API | If an API exists |
| `examples.json` | A call and its real answer | A test run | If an API or a command line exists |
| `questions.json` | ID, question, answer, kind of reader and source | A person | No |
| `cases.json` | The rows of a data table, and the note of each row | The evaluation run | No |
| `latency.json` | Each step: name, measured value, target and unit | A measure run | No |
| The drawings | 1 SVG file for each diagram, with a text alternative | A person or a tool | No |
| The documents | Each Markdown document with a title and a description | A person | Yes |
| The version | The commit and the date | Git, at the build | Yes |

## How to read each source

| Source | How |
|---|---|
| A Makefile | Read each target with the text after `##`. A target with no text goes to the owner as a question |
| `package.json` | Read `scripts`. The name says little, so ask for 1 sentence for each one |
| A command line | Import the parser and walk its options. Do not read the text of `--help` |
| An API | Ask the framework for its schema, such as `app.openapi()`. Do not write the schema by hand |
| Results | Read the file of the last evaluation run. Copy the goal and the verdict too, and compute no verdict in the page |
| Tests | Read the JUnit file. Show the date of the run |
| The commit | Run `git rev-parse --short=7 HEAD` at the build. The date is the date of the commit |

## Before you trust a source

- Send each documented call to a real service, and compare the status code and the answer. A schema can miss an error status.
- If `docs sources` prints `found, not counted`, count that source in the export and tell the owner the count.
- If `docs sources` prints `none found`, it found no file of that kind. This does not prove that the project has none. An API can make its schema only when it runs, and a command line can be 1 script.
- Search the code for the kind, such as the routes of a web framework or an argument parser. If you find it, export it from there.
- If the search finds nothing, say on the page that the project does not have it, and name what to use in its place. Tell the owner about it in the report.
- If a file has personal data or a secret, stop and tell the owner. Export only the columns that the page shows.
