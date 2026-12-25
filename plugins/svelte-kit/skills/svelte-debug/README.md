---
description: "The guide to the skill svelte-debug."
tags: [readme, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# svelte-debug

Go from the symptom to 1 proven cause, and correct the app at that place.

## What it does

The `facts` and `audit` commands find the common causes in the files: a missing theme, 2 versions, a wrong event, a lost snippet. The table of symptoms gives the next check for the rest.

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

- `svelte-debug-trigger`
- `svelte-debug-plain-trigger`
- `svelte-debug-behaviour`
- `svelte-debug-event`
- `svelte-debug-options`
- `svelte-debug-phone`
- `svelte-debug-no-trigger`

## References and examples

- [references/symptoms.md](references/symptoms.md): from each symptom to its causes.
- [examples/facts.md](examples/facts.md): a page that stays dark: the last finding is the cause.
- [examples/audit.md](examples/audit.md): a question that does nothing: the code SV-13 names its event.

## Limits

- The facts of the installed version are the only source of a prop, a snippet or an event. If a file does not name it, it does not exist.
- The commands read files. For a fault that shows only in the browser, open the page and its console.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
