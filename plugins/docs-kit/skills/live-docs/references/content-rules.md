---
description: "The rules for the text of a docs site, each with a good and a bad example, for the skill live-docs."
tags: [reference, docs-kit]
timestamp: 2026-12-29T18:00:00Z
---

# Content rules

Bottom line: start each part with the answer, take each fact from a file, and say what does not exist.

## The rules

| Rule | Good | Bad |
|---|---|---|
| Take each number from a data file | The tile reads `results.json` | "The totals are right in 98% of the cases" in the Markdown |
| Show each fact 1 time, and link to it | "See the table of the commands" with a link | The same commands in 2 parts |
| Say what does not exist, and name what to use | "The project has no API. Use the command line" | No word about an API |
| Give each claim its source | A link to the result file or the command that proves it | "It is reliable" |
| Keep the text in Markdown and the data in files | A part reads its text with the Markdown component | The text of a part in a page file |
| Keep the prose of 1 part to 450 words | The details are in a table or on a document page | 3 windows of text before the first table |
| Put a warning in a Callout | A Callout with "This command deletes the test data" | The same words in the middle of a paragraph |
| Mark each value of an AI model | "Written by a model, and not checked by a person" | The value with no mark |
| Say on each page which data is test data | "The orders on this page are test data" | A list of names with no word about them |
| Give each page 1 `h1`, and skip no level | `h1`, then `h2`, then `h3` | 1 `h1` for each part |

## Commands

- A copied command works as it is. Write `make orders STORE=north`, and not `make orders STORE=<store>`.
- If the reader must change a value, give an example that works. Then say in the sentence which word to change.
- Put 1 command in a sentence, and more than 1 in a code block.
- Put no link directly under an InlineCommand in the same text block. An InlineCommand is 26 px high, so the 2 targets are too near for a finger.
- Put the link in the sentence before the command, or start a new paragraph for it.

## Words

- Use 1 name for 1 thing: the name that the code uses.
- The first sentence of a part gives the answer to the first question of its reader.
- A link says where it goes. "The time limit of a return" is good, and "here" is not.
- Keep the `id` of a section when its title changes. An old link then still works.

## Diagrams and charts

- Give each diagram a table with the same boxes, each with a link to its section.
- Give each chart a table with the same numbers.
- Draw with the colour variables of `theme.md`. 1 file then works in both modes.
- Give each table and each scroll box its own name. 2 tables with the name "Table" help nobody.
