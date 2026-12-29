---
description: "The guide to the skill react-upgrade."
tags: [readme, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# react-upgrade

Upgrade all `@odere-pro` packages in 1 step, and let the difference of the facts tell what to change.

## What it does

The `facts` command prints the installed versions and each package that does not fit. The model compares the facts of the old and the new version for the components that the app uses, and changes the code.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_react.facts --root tests/fixtures/shop-clean
PYTHONPATH=src python3 -m ui_react.audit --root tests/fixtures/shop-clean
PYTHONPATH=src python3 -m ui_react.theme --root tests/fixtures/shop-clean --css src/styles/theme.css
```

## Code

| Module | Test |
|---|---|
| `src/ui_react/facts.py` | `src/ui_react/test_ui_facts.py`, `src/ui_react/test_skill_examples.py` |
| `src/ui_react/audit.py` | `src/ui_react/test_ui_audit.py`, `src/ui_react/test_ui_rules_react.py`, `src/ui_react/test_skill_examples.py` |
| `src/ui_react/theme.py` | `src/ui_react/test_ui_theme.py`, `src/ui_react/test_skill_examples.py` |

## Evals

- `react-upgrade-trigger`
- `react-upgrade-behaviour`
- `react-upgrade-removed`
- `react-upgrade-no-trigger`

## References and examples

- [references/order.md](references/order.md): where the changes are written, and the way back.
- [examples/facts.md](examples/facts.md): an upgrade that stopped in the middle: 2 versions of 1 package.

## Limits

- From version 1.0.0, only a new major version can break the app. An app that starts below 1.0.0 passes versions that can. Read each changelog entry between the 2 versions.
- The commands open no network. They do not know the newest version.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
