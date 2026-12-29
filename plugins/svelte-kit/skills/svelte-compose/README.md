---
description: "The guide to the skill svelte-compose."
tags: [readme, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# svelte-compose

Build the screen from the pattern of the installed version, then join its parts with state and events.

## What it does

The model picks a pattern of the facts and reads the file of each part. It builds the page with fixed data first, and joins the parts with `$state` after that. The `audit` command checks the page.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_svelte.facts --root tests/fixtures/shop-clean
PYTHONPATH=src python3 -m ui_svelte.audit --root tests/fixtures/shop-clean
```

## Code

| Module | Test |
|---|---|
| `src/ui_svelte/facts.py` | `src/ui_svelte/test_ui_facts.py`, `src/ui_svelte/test_skill_examples.py` |
| `src/ui_svelte/audit.py` | `src/ui_svelte/test_ui_audit.py`, `src/ui_svelte/test_ui_rules_svelte.py`, `src/ui_svelte/test_skill_examples.py` |

## Evals

- `svelte-compose-trigger`
- `svelte-compose-behaviour`
- `svelte-compose-document`
- `svelte-compose-plan` in `tests/evals/` of the repo, with `design-principles`
- `svelte-compose-no-trigger`

## References and examples

- [references/events.md](references/events.md): how to join the parts with state and events.
- [references/page-changes.md](references/page-changes.md): what SvelteKit keeps when the page changes.
- [references/gaps.md](references/gaps.md): what to do when the facts do not cover the need, the widths of a grid, and the columns of a table on a phone.
- [examples/screen.md](examples/screen.md): a screen with a filter, a question and an undo.
- [examples/audit.md](examples/audit.md): the check of the app of that screen.

## Limits

- The facts of the installed version are the only source of a prop, a snippet or an event. If a file does not name it, it does not exist.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The command `audit` counts the `seal` of a page together with its layouts and its parts. A part that it cannot find is your work.
