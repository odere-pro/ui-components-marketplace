---
description: "The guide to the skill react-compose."
tags: [readme, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# react-compose

Build the screen from the pattern of the installed version, then join its parts with state and events.

## What it does

The model picks a pattern of the facts and reads the file of each part. It builds the page with fixed data first, and joins the parts with `useState` after that. The `audit` command checks the page.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_react.facts --root tests/fixtures/shop-clean
PYTHONPATH=src python3 -m ui_react.audit --root tests/fixtures/shop-clean
```

## Code

| Module | Test |
|---|---|
| `src/ui_react/facts.py` | `src/ui_react/test_ui_facts.py`, `src/ui_react/test_skill_examples.py` |
| `src/ui_react/audit.py` | `src/ui_react/test_ui_audit.py`, `src/ui_react/test_ui_rules_react.py`, `src/ui_react/test_skill_examples.py` |

## Evals

- `react-compose-trigger`
- `react-compose-behaviour`
- `react-compose-document`
- `react-compose-plan` in `tests/evals/` of the repo, with `design-principles`
- `react-compose-no-trigger`

## References and examples

- [references/events.md](references/events.md): how to join the parts with state and events.
- [references/page-changes.md](references/page-changes.md): what React keeps when the page or the record changes.
- [references/gaps.md](references/gaps.md): what to do when the facts do not cover the need, the widths of a grid, and the columns of a table on a phone.
- [examples/screen.md](examples/screen.md): a screen with a filter, a question and an undo.
- [examples/audit.md](examples/audit.md): the check of the app of that screen.

## Limits

- The facts of the installed version are the only source of a prop, a place for content or an event. If a file does not name it, it does not exist.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The command `audit` counts the `seal` of a view together with its parts. A part that it cannot find, or a route that a router picks, is your work.
