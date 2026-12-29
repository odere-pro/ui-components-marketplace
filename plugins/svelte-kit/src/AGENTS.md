---
description: "Map of the svelte-kit source folder."
tags: [agents, src]
timestamp: 2026-12-25T13:30:00Z
---

# src

**Bottom line:** `src/` holds one package: `ui_svelte`. It reads a Svelte or SvelteKit app and prints its facts, its faults and its contrast ratios. It writes no file.

## Why

The 8 skills hold a method. The package gives them the part that code can prove, so a skill does not guess a version, a prop or a ratio.

## How

| Package | What it does | Imports |
|---|---|---|
| `ui_svelte` | The commands `facts`, `audit` and `theme` for an app that uses the `@odere-pro` components | none |

- **Tests:** the package keeps its `test_*.py` files next to its modules. The fixtures are in `plugins/svelte-kit/tests/fixtures/`.
- **Fixtures:** `node_modules` holds the real facts of version 1.0.0. `shop-clean` passes each command. `shop-faults` has a fault for each command. `shop-mixed` has 2 versions of 1 package.
- **Real build:** on 2026-12-25, `shop-clean` was built with SvelteKit 3.7.0, Svelte 5.63.0 and the packed packages. `svelte-check` gave 0 errors and 0 warnings. Its test file passed 5 times in Chromium. The gate does not repeat it. The test file changed for version 1.0.0 and did not run in a browser since then.
