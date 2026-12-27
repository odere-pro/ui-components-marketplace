---
description: "The guide to the skill svelte-theme."
tags: [readme, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# svelte-theme

Change the `--ui-` variables in 1 file of the app, for both modes, and prove the contrast with a command.

## What it does

The `theme` command puts the CSS of the app over the installed theme. It computes the ratio of each colour pair in 4 states: the system setting and `data-mode`, each in dark and light.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_svelte.facts --root tests/fixtures/shop-clean
PYTHONPATH=src python3 -m ui_svelte.theme --root tests/fixtures/shop-clean --css src/styles/theme.css
```

## Code

| Module | Test |
|---|---|
| `src/ui_svelte/facts.py` | `src/ui_svelte/test_ui_facts.py`, `src/ui_svelte/test_skill_examples.py` |
| `src/ui_svelte/theme.py` | `src/ui_svelte/test_ui_theme.py`, `src/ui_svelte/test_skill_examples.py` |

## Evals

- `svelte-theme-trigger`
- `svelte-theme-behaviour`
- `svelte-theme-no-trigger`

## References and examples

- [references/modes-and-layers.md](references/modes-and-layers.md): the 3 blocks, the layers and the codes of the command.
- [examples/theme-faults.md](examples/theme-faults.md): a theme with 4 faults.
- [examples/theme-pass.md](examples/theme-pass.md): a theme that passes.

## Limits

- A ratio comes from the command only. A colour that it cannot read, such as `lab()` or an `oklch()` colour outside sRGB, is a finding and not a pass.
- If no variable changes what the owner wants, say so. Do not reach into the component.
- The command does not read the high contrast setting of the system or the colours of a print page.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
