---
description: "The guide to the skill react-build."
tags: [readme, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# react-build

Pick the component that fits the need, write it with the props of the installed version, and give each state.

## What it does

The model reads the index of the facts, then only the file of the component that it needs. The `audit` command checks the props, the content, the events and the form values of the new code. It also checks the plain HTML, the colours, the sizes, the headings and the labels.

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

- `react-build-trigger`
- `react-build-behaviour`
- `react-build-settings`
- `react-build-content`
- `react-build-story` in `tests/evals/` of the repo, with `storybook-kit`
- `react-build-no-trigger`

## References and examples

- [references/syntax.md](references/syntax.md): content, events, form values, classes and texts with braces.
- [references/states.md](references/states.md): the states of a part and how to show each one.
- [examples/audit.md](examples/audit.md): the check of 1 page.
- [examples/states.md](examples/states.md): a table with its empty state and its error.

## Limits

- The facts of the installed version are the only source of a prop, a place for content or an event. If a file does not name it, it does not exist.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The `audit` command reads the markup of 1 file at a time. It does not follow a value through a variable.
