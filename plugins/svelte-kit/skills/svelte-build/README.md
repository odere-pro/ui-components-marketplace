---
description: "The guide to the skill svelte-build."
tags: [readme, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# svelte-build

Pick the component that fits the need, write it with the props of the installed version, and give each state.

## What it does

The model reads the index of the facts, then only the file of the component that it needs. The `audit` command checks the new code: the props, the snippets, the events, the plain HTML, the colours, the sizes, the headings and the labels.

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

- `svelte-build-trigger`
- `svelte-build-behaviour`
- `svelte-build-settings`
- `svelte-build-content`
- `svelte-build-story` in `tests/evals/` of the repo, with `storybook-kit`
- `svelte-build-no-trigger`

## References and examples

- [references/syntax.md](references/syntax.md): snippets, events, attachments, classes and texts with braces.
- [references/states.md](references/states.md): the states of a part and how to show each one.
- [examples/audit.md](examples/audit.md): the check of 1 page.
- [examples/states.md](examples/states.md): a table with its empty state and its error.

## Limits

- The facts of the installed version are the only source of a prop, a snippet or an event. If a file does not name it, it does not exist.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The `audit` command reads 1 file at a time. It does not follow a value through a variable.
