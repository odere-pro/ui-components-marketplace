---
description: "The guide to the skill svelte-setup."
tags: [readme, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# svelte-setup

Make a Svelte or SvelteKit app ready for the `@odere-pro` components, and prove it with 1 component on 1 page.

## What it does

The `facts` command reads the installed packages, the document and the root layout. It tells what is missing: a package, the theme, the language or the script of the mode. The model adds the missing parts and runs the command again.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_svelte.facts --root tests/fixtures/shop-clean
```

## Code

| Module | Test |
|---|---|
| `src/ui_svelte/facts.py` | `src/ui_svelte/test_ui_facts.py`, `src/ui_svelte/test_skill_examples.py` |

## Evals

- `svelte-setup-trigger`
- `svelte-setup-behaviour`
- `svelte-setup-no-trigger`

## References and examples

- [references/modes.md](references/modes.md): the 3 kinds of mode and what each one needs.
- [examples/facts-before.md](examples/facts-before.md): an app with 3 faults.
- [examples/facts-after.md](examples/facts-after.md): the same app after the setup.

## Limits

- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The components need Svelte 5.57 or newer. For an older Svelte, upgrade the app first.
- The command reads files. It cannot see a page that a server makes at run time.
