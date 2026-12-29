---
description: "Map of the astro-kit source folder."
tags: [agents, src]
timestamp: 2026-12-23T12:00:00Z
---

# src

**Bottom line:** `src/` holds one package: `ui_astro`. It reads an Astro app and prints its facts, its faults and its contrast ratios. It writes no file.

## Why

The 9 skills hold a method. The package gives them the part that code can prove, so a skill does not guess a version, a prop or a ratio.

## How

| Package | What it does | Imports |
|---|---|---|
| `ui_astro` | The commands `facts`, `audit`, `theme` and `docs` for an app that uses the `@odere-pro` components | none |

- **Tests:** the package keeps its `test_*.py` files next to its modules. The fixtures are in `plugins/astro-kit/tests/fixtures/`.
- **Fixtures:** `node_modules` holds the real facts of version 1.0.0. `shop-clean` passes each command. `shop-faults` has a fault for each command. `shop-mixed` has 2 versions of 1 package. `docs-orders` is a project with a right docs site, and `docs-faults` is the same site with 7 faults.
- **Real build:** on 2026-12-23, `shop-clean` was built with Astro 7.5.2 and its test file passed in Chromium. The gate does not repeat it. The test file changed for version 1.0.0 and did not run in a browser since then.
