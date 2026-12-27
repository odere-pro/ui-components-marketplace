---
description: "The guide to the skill react-setup."
tags: [readme, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# react-setup

Make a React app ready for the `@odere-pro` components, and prove it with 1 component on 1 page.

## What it does

The `facts` command reads the installed packages, the document and the file that starts the app. It tells what is missing: a package, the theme, the language or the script of the mode. The model adds the missing parts and runs the command again.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_react.facts --root tests/fixtures/shop-clean
```

## Code

| Module | Test |
|---|---|
| `src/ui_react/facts.py` | `src/ui_react/test_ui_facts.py`, `src/ui_react/test_skill_examples.py` |

## Evals

- `react-setup-trigger`
- `react-setup-behaviour`
- `react-setup-no-trigger`

## References and examples

- [references/modes.md](references/modes.md): the 3 kinds of mode and what each one needs.
- [examples/facts-before.md](examples/facts-before.md): an app with 3 faults.
- [examples/facts-after.md](examples/facts-after.md): the same app after the setup.

## Limits

- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The line `mismatch` of `facts` tells if the React of the app is too old for the package. Upgrade React first, with its own guide.
- The command reads files. It cannot see a page that a server makes at run time.
