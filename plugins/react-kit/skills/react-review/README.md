---
description: "The guide to the skill react-review."
tags: [readme, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# react-review

Give a ranked list of faults with a place and a fix. Code finds the mechanical part, and the model judges the rest.

## What it does

The `audit` command reads the `.tsx`, `.jsx` and `.css` files and compares them with the facts of the installed version. The model opens each place, removes a wrong finding and judges what code cannot see.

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

- `react-review-trigger`
- `react-review-behaviour`
- `react-review-controls`
- `react-review-packages`
- `react-review-design` in `tests/evals/` of the repo, with `design-principles`
- `react-review-no-trigger`

## References and examples

- [references/questions.md](references/questions.md): the codes of the command and the questions for the model.
- [examples/audit.md](examples/audit.md): the review of an app with 11 faults.
- [examples/facts.md](examples/facts.md): the setup of the same app.

## Limits

- The type check `tsc` checks types. This skill checks the use of the components. Run both.
- The command reads text. It does not open the page, so it finds no fault of the layout.
- It counts the `h1` and the `seal` of a view together with its parts. A part that it cannot find, or a route that a router picks, is a question for you.
- The facts of the installed version are the only source of a prop, a place for content or an event. If a file does not name it, it does not exist.
