---
description: "The guide to the skill astro-check."
tags: [readme, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# astro-check

Give a ranked list of faults with a place and a fix. Code finds the mechanical part, and the model judges the rest.

## What it does

The `audit` command reads the `.astro` and `.css` files and compares them with the facts of the installed version. The model opens each place, removes a wrong finding and judges what code cannot see.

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

- `astro-check-trigger`
- `astro-check-behaviour`
- `astro-check-controls`
- `astro-check-packages`
- `astro-check-design` in `tests/evals/` of the repo, with `design-principles`
- `astro-check-no-trigger`

## References and examples

- [references/questions.md](references/questions.md): the codes of the command and the questions for the model.
- [examples/audit.md](examples/audit.md): the review of an app with 9 faults.
- [examples/facts.md](examples/facts.md): the setup of the same app.

## Limits

- The command reads text. It does not open the page, so it finds no fault of the layout.
- It counts the `h1` and the `seal` of a page together with its layout and its parts. A part that it cannot find is a question for you.
- The facts of the installed version are the only source of a prop, a slot or an event. If a file does not name it, it does not exist.
