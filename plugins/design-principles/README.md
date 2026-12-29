---
description: "The guide to the plugin design-principles: 4 skills, 8 references with sources and 2 commands to design and review an interface."
tags: [readme, design-principles]
timestamp: 2026-12-23T12:00:00Z
---

# design-principles

Bottom line: design-principles gives an agent 4 skills to plan a screen, review one, choose its colours and design the interface of an agent. Each principle has a primary source, and code computes each contrast ratio. It works with any framework and needs no component library.

## Install

In Claude Code 2.1.275 or later, one line is sufficient:

```text
/plugin install design-principles --marketplace odere-pro/ui-components-marketplace
```

Or in a shell:

```bash
claude plugin marketplace add odere-pro/ui-components-marketplace
claude plugin install design-principles@ui-components-marketplace --scope project
```

The commands need `python3` 3.11 or later and no other package.

## Skills

Ask in your own words. The request starts the skill.

| Skill | Use it to | Example of a request |
|---|---|---|
| [`design-screen`](skills/design-screen/README.md) | Plan a screen before the code: the job, the main action, each state, the words, the keyboard path and a phone width | "We need a page to report a damaged package. What goes on it?" |
| [`design-review`](skills/design-review/README.md) | Get a ranked list of findings for a screen, a picture or code. It changes no file | "What is wrong with this checkout page?" |
| [`design-colour`](skills/design-colour/README.md) | Choose and check colours by role, in light and dark mode | "Is #8a8a8a on #f4f4f4 readable?" |
| [`design-agent-ui`](skills/design-agent-ui/README.md) | Design a chat, a task list, tool activity, an approval or a failure of an agent | "When must our assistant ask before it sends an email?" |

The plugin works alone and with any framework.

## Principles

Each principle has an ID, a source and a way to check it. A review cites the ID, so you can look it up.

| Reference | IDs | Topic |
|---|---|---|
| [accessibility](references/accessibility.md) | `ACC` | The Web Content Accessibility Guidelines (WCAG) 2.2 at level AA, native HTML and dialogs |
| [agent-ui](references/agent-ui.md) | `AGT` | Scope, progress, stop, approval, undo, trust and failure of an agent |
| [colour](references/colour.md) | `COL` | Contrast, roles, one accent, dark mode and forced colours |
| [content](references/content.md) | `CON` | Plain words, labels, buttons and error messages |
| [hierarchy](references/hierarchy.md) | `HIE` | Groups, order of importance, grid and headings |
| [motion](references/motion.md) | `MOT` | Response times, progress, duration and reduced motion |
| [type-and-space](references/type-and-space.md) | `TYP` | Line length, sizes, scale and spacing |
| [usability](references/usability.md) | `USE` | Status, a way out, consistency, errors and shortcuts |

A written rule of your project wins over a principle. Put your rules in the `AGENTS.md` or the design guide of the project, and the skills read them first.

## Commands

Run each command with `PYTHONPATH=<plugin>/src`. They read only. They open no network and write no file.

| Command | What it gives |
|---|---|
| `python3 -m ui_principles.contrast "<front>" "<ground>"` | The contrast ratio of one pair, and PASS or FAIL |
| `python3 -m ui_principles.contrast --pairs <file>` | The same for many pairs, one on each line. `-` reads the lines from the input |
| `python3 -m ui_principles.sources` | Each principle with no ID or no source, each ID that occurs 2 times, and each skill that cites an unknown ID |

```text
$ python3 -m ui_principles.contrast "#777" "#fff"
FAIL 4.47:1, needs 4.5:1: #777 on #fff
contrast: 1 finding in 1 pair
```

- `--need` sets the lowest ratio that passes. The default is 4.5 for text. Use 3 for large text, an edge or an icon.
- `--over` gives the solid colour below a see-through ground.
- A line of a file is `<name> | <front> | <ground> | <need> | <over>`. The last 2 parts are optional.
- The command reads hex with 3, 4, 6 or 8 digits, `rgb()`, `rgba()`, `hsl()`, `hsla()` and `oklch()`.
- Exit codes: 0 for a pass, 1 for a finding, 2 for bad input. A colour that the command cannot read is bad input and never a pass.

## Evals

Each skill has 3 cases in `evals/`: a request that starts it, a near request that does not, and a task with planted facts. The trigger case also fails if another skill of this plugin starts. [docs/design-evals.md](docs/design-evals.md) holds the results, the cost and the limits.

## Limits

- The skills find probable faults and make proposals. They do not replace a test with users or an accessibility audit.
- The numbers for type, space and motion are from guides, not from a standard. Your project scale wins.
- The principles for agent interfaces come from young collections of patterns. They change faster than the others.
- `contrast` measures a pair that you give it. It does not find the pairs of a page.
