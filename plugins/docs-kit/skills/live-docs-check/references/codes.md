---
description: "Each code of the commands spec, blocks and check of a live docs site, with what it finds and what only a browser proves."
tags: [reference, docs-kit]
timestamp: 2026-12-30T04:10:00Z
---

# The codes of the checks

Bottom line: each line of a finding starts with a code. The 2 letters name the command and the kind of the fault, and this page says what each code finds.

## How to rank the findings

1. First the faults of facts: `LD-28`, `LD-30`, `LD-16` and `LD-29`. The reader gets a wrong value, an old commit, a command that fails or a dead link.
2. Then the faults of the thread: `SP-03`, `SP-04`, `SH-02`, `SH-05`, `SH-06` and `SH-07`. The site is not the fixed thread on 1 page.
3. Then the other faults of the shape, and the faults of the policy and the size.

## `spec`: the spec file

`SP-01` to `SP-11` are in [the reference of the spec file](../../live-docs/references/spec.md#the-codes-of-spec). A `note` line is no finding: it is a question for the owner.

## `blocks`: the installed facts

| Code | What it finds |
|---|---|
| `BL-01` | A block needs a component that the installed facts do not have. The version of the package is too old |
| `BL-02` | The app has no package of the 3 libraries with facts |

## `check`: the facts of the built pages

| Code | What it finds | Option that it needs |
|---|---|---|
| `LD-1` | A page with not exactly 1 `h1` or 1 `main`, with no title or no description, or with an id 2 times | None |
| `LD-16` | A command to copy with a part to replace, such as `<store>` | None |
| `LD-18` | 2 tables or 2 scroll boxes with the same name on 1 page | None |
| `LD-28` | A result that does not show its value of `results.json` next to its name | `--data` |
| `LD-29` | A link or a file address with no target in the site. The case of each letter counts | `--base` for a site in a sub-folder |
| `LD-30` | A page foot with no commit, or with a commit that is not the commit of the project | `--root` |
| `LD-33` | A file from another host, a script in the page with no hash in a `meta` policy before it, an inline style, a `style` attribute or an event attribute | None |
| `LD-34` | More than 30 kilobytes (KB) of compressed scripts on 1 page. For Svelte and React it is a `note` line | None |

## `check`: the shape of the built pages

Each of these codes needs `--spec`.

| Code | What it finds |
|---|---|
| `SH-01` | No Frame of the kit, or a Frame with no left column, no right column, no `sideControls` or no `rightWideOnly` |
| `SH-02` | The PartNav, the parts or the sections differ from the spec: an entry, an order, a number or an id |
| `SH-03` | No ProgressBar for the reading progress |
| `SH-04` | A part with not exactly 1 Toc and 1 PartMenu |
| `SH-05` | No PageTitle before part 1, or an `h1` outside the PageTitle |
| `SH-06` | A part of the thread on a page of its own |
| `SH-07` | A link to the previous or the next part |
| `SH-08` | A page with no PageFoot |
| `SH-09` | The left column: no name of the site, a missing link of the spec, a missing part of the foot, a wrong order, a foot with no box of its own, or a mode control that shows text |
| `SH-10` | A row of the commands with no InlineCommand in its first cell |
| `SH-11` | No SearchDialog, a dialog in the left column, no search opener in the left column, or no opener outside it |
| `SH-12` | A code block with no copy control |
| `SH-13` | The CSS of the site changes a part of the kit: a class of the kit in a selector, a fixed colour or a fixed font size |
| `SH-14` | A control of a side column that is not the toggle of the Frame |

## The lines `not checked`

| Line | Why | What to do |
|---|---|---|
| `not checked: LD-28` | No `--data`, or the folder has no `results.json` that code can read | Give the folder of the data files |
| `not checked: LD-30` | No `--root`, or the project has no commit | Give the root of the project |
| `not checked: SH-01 to SH-14` | No `--spec`, or the spec file has a fault of the thread | Give the spec file, or correct it with `spec` first |

A line `not checked` is not a pass. If the option was given and the check cannot run, the exit code is 1.

## What only a browser proves

`check` opens no page. Name each of these looks in the report as not done, or do it with the test skill of the library plugin.

- The foot of the left column is at the bottom at 1440 px.
- Each item of a side column has 1 line, and each head cell of a table has 1 line.
- `aria-expanded` of each column button is equal to the state of its column.
- The icon of each column button and the icon of the mode control, in both modes.
- The search opens with its shortcut, and a press on a command copies it.
- The page does not scroll to the side at 375 px and 320 px.
- The console has no message about the policy. A script can add a `style` attribute that the built file does not have.
