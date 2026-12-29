---
description: "The guide to the skill astro-debug."
tags: [readme, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# astro-debug

Go from the symptom to 1 proven cause, and correct the app at that place.

## What it does

The `facts` and `audit` commands find the common causes in the files: a missing theme, 2 versions, a wrong prop. The table of symptoms gives the next check for the rest.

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

- `astro-debug-trigger`
- `astro-debug-plain-trigger`
- `astro-debug-behaviour`
- `astro-debug-options`
- `astro-debug-phone`
- `astro-debug-no-trigger`

## References and examples

- [references/symptoms.md](references/symptoms.md): from each symptom to its causes.
- [examples/facts.md](examples/facts.md): a page that stays dark: the last finding is the cause.
- [examples/audit.md](examples/audit.md): a build that stops at a prop: the code AK-08 names it.

## Limits

- The facts of the installed version are the only source of a prop, a slot or an event. If a file does not name it, it does not exist.
- The commands read files. For a fault that shows only in the browser, open the page and its console.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
