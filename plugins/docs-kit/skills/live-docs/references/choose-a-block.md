---
description: "Good and bad choices of a component for a live docs site, each one from an earlier session, with the reason."
tags: [reference, docs-kit]
timestamp: 2026-12-29T23:30:00Z
---

# Choose a block

Bottom line: each bad choice here occurred on a real site, and the kit already had the good one. Read the index of the installed facts before you write a local part.

## How to read the tables

- "Bad" is what an earlier session built. "Good" is the part of the kit for the same need.
- A text in double quotes in the column "Why" is the words of the owner.
- This file names the components and 8 props. For each other prop, read the facts file of the component.
- The facts file is `node_modules/@odere-pro/ui-components-kit-<library>/dist/facts/<Component>.md`.
- [blocks.md](blocks.md) lists the components of each block. [mistakes.md](mistakes.md) names the check for each mistake.

## Code and commands

| Need | Bad | Good | Why |
|---|---|---|---|
| A code block | A plain `pre` and `code`, with no copy control | A CopyButton with `language` around the block | "the code block must be easy to copy paste, looks U use wrong component" |
| The place of the copy button | An own row above the block | The button of the kit, which is in the block. Add no row | "copy button must be in the code block" |
| A command in a table cell | A CopyButton with `labelHidden` | An InlineCommand in the first cell | At 390 px the letters of the command split, and the button covered 45 of 70 commands |
| A command in a sentence | Inline code that does not copy | An InlineCommand | "all invocable commanf must be able to be a code block able to copy" |
| The arguments of a command | A row that opens, and no copy control in it | An InlineCommand in the first cell, and the row still opens | The row note replaced the copy control, so the command did not copy |
| Code colours | Hex colours in the CSS of the site | The highlighter at the build, with classes that use the variables of the kit | "as for colours use ui-component-kit colours". A `style` attribute also breaks the policy of the site |

## The shell

| Need | Bad | Good | Why |
|---|---|---|---|
| Side columns | An own component for the columns, with its script, its CSS and an own grid | The Frame with `leftLabel`, `rightLabel`, `sideControls` and `rightWideOnly` | The kit keeps the widths, the closed state and the first paint. "Do not duplicate components" |
| The buttons of the side columns | The same icon for the 2 buttons, then chevrons, then an own state | The buttons that the Frame draws. Local CSS only for the icon, as [layout.md](layout.md#the-buttons-of-the-side-columns) says | "the chevron icon is no correct for sidebars open close". "all toggle buttons must havetoggle state" |
| The sections on a narrow screen | The right Toc hidden, and nothing more | A PartMenu in each part, and `rightWideOnly` on the Frame | Under 1,266 px the reader had no list of the sections |
| A PartMenu and a right column | The example of the kit copied with no `rightWideOnly` | The PartMenu and `rightWideOnly` together | With no `rightWideOnly`, the list of the sections shows 2 times |
| The mode | A ModeSwitch with 4 texts, and own markup around it | A Button with `iconAlone` and the label "Dark mode", in an element with `data-ui-mode` | "Icon only". Kit 1.0.0 has no icon form: a kit gap. [layout.md](layout.md#the-mode-button) has the steps |
| The foot of a page | A local page foot | The PageFoot of the kit, with the commit and the date | Kit 1.0.0 has the PartMenu, the PageFoot and the code colours. "use what you can remove what is missing, force ui-component-kit usage" |
| The first screen | The page starts in the part "Idea" | A PageTitle, 1 sentence and 2 to 4 start Cards. No part is current | "page title is missing, I expect there to have title like a little landing page then sections" |
| The head of a part | A Kicker and a Lead on each part | A Part with its number and its title only | "no need to add small explanation to under the header" |

## Content

| Need | Bad | Good | Why |
|---|---|---|---|
| A warning or a condition | "Do not expose it to a network" in a paragraph | A Callout | A warning in a sentence is easy to miss |
| 2 to 6 main numbers | A Card for each number | StatTiles, each with its goal and a Badge for the verdict | A tile says if the value meets its goal. A Card is a start link or a group |
| A chart of a budget | A line label "1.709 s" under the legend "Target", no number on the bars, a chart of 932 px | "Target 2 s", a number on each bar, and a Table with the same numbers | The target line showed the measured value, so the chart gave a wrong fact |
| Fewer rows of a table | Tabs above the table | A FilterBar with the Table | The FilterBar gives the count of the rows, and a search result can show a hidden row |
| The detail of a row | A panel after the table | The note row directly under the pressed row, with Escape and a close button | The panel opened 1,393 px below the press, with no ID and no close control |

## Values and names

| Need | Bad | Good | Why |
|---|---|---|---|
| A colour or a size | The CSS of the site changed values of the kit: text of 14 px, weak text on glass at 1.53:1 | No own colour and no own size. Change a `--ui-` variable only with the theme skill | The text failed the contrast limit, and the next kit version breaks the rule |
| The name of a prop, an icon or an import | A guessed name: an icon `book`, a behaviour file that does not exist | The name from the facts of the installed package | The app can have another version than the one you remember |
| A part that no block has | A local component as the first step | The index of the facts first. Then name the gap in the report | An earlier site had 5 local parts that kit 1.0.0 already had |

## The table of the commands

The block is `command-reference`: a FilterBar, a Table and an InlineCommand.

1. Put an InlineCommand in the first cell of each row. A press on it copies the command.
2. Keep the note of the row. A press on the row still opens it for the arguments.
3. Write each command so that it works as it is, with no part to replace.
4. Give each group of commands a chip in the FilterBar.

- The owner wants both controls: the row press of the kit, and a copy control in the row.
- SH-10 finds a row of this block with no InlineCommand in its first cell.
- The model is the table `#each-make-target` of the model site.
