---
description: "The guide to the skill react-debug."
tags: [readme, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# react-debug

Go from the symptom to 1 proven cause, and correct the app at that place.

## What it does

The `facts` and `audit` commands find the common causes in the files: a missing theme, 2 versions, a wrong event, a lost content. The table of symptoms gives the next check for the rest.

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

- `react-debug-trigger`
- `react-debug-plain-trigger`
- `react-debug-behaviour`
- `react-debug-event`
- `react-debug-options`
- `react-debug-phone`
- `react-debug-no-trigger`

## References and examples

- [references/symptoms.md](references/symptoms.md): from each symptom to its causes.
- [examples/facts.md](examples/facts.md): a page that stays dark: the last finding is the cause.
- [examples/audit.md](examples/audit.md): a question that does nothing: the code RK-13 names its event.

## Limits

- The facts of the installed version are the only source of a prop, a place for content or an event. If a file does not name it, it does not exist.
- The commands read files. For a fault that shows only in the browser, open the page and its console.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
