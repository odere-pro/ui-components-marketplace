---
description: "The guide to the skill astro-build."
tags: [readme, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# astro-build

Pick the component that fits the need, write it with the props of the installed version, and give each state.

## What it does

The model reads the index of the facts, then only the file of the component that it needs. The `audit` command checks the new code: the props, the plain HTML, the colours, the sizes, the headings and the labels.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_astro.facts --root tests/fixtures/shop-clean
PYTHONPATH=src python3 -m ui_astro.audit --root tests/fixtures/shop-clean
```

## Code

| Module | Test |
|---|---|
| `src/ui_astro/facts.py` | `src/ui_astro/test_ui_facts.py`, `src/ui_astro/test_skill_examples.py` |
| `src/ui_astro/audit.py` | `src/ui_astro/test_ui_audit.py`, `src/ui_astro/test_skill_examples.py` |

## Evals

- `astro-build-trigger`
- `astro-build-behaviour`
- `astro-build-settings`
- `astro-build-story` in `tests/evals/` of the repo, with `storybook-kit`
- `astro-build-no-trigger`

## References and examples

- [references/states.md](references/states.md): the states of a part and how to show each one.
- [examples/audit.md](examples/audit.md): the check of 1 page.
- [examples/states.md](examples/states.md): a table with its empty state and its error.

## Limits

- The facts of the installed version are the only source of a prop, a slot or an event. If a file does not name it, it does not exist.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The `audit` command reads 1 file at a time. It does not follow a value through a variable.
