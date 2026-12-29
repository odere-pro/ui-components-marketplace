---
description: "Map of the react-kit source folder."
tags: [agents, src]
timestamp: 2026-12-27T17:30:00Z
---

# src

**Bottom line:** `src/` holds one package: `ui_react`. It reads a React app and prints its facts, its faults and its contrast ratios. It writes no file.

## Why

The 8 skills hold a method. The package gives them the part that code can prove, so a skill does not guess a version, a prop or a ratio.

## How

| Package | What it does | Imports |
|---|---|---|
| `ui_react` | The commands `facts`, `audit` and `theme` for an app that uses the `@odere-pro` components | none |

- **Tests:** the package keeps its `test_*.py` files next to its modules. The fixtures are in `plugins/react-kit/tests/fixtures/`.
- **Fixtures:** `node_modules` holds the real facts of version 1.0.0. `shop-clean` passes each command. `shop-faults` has a fault for each command. `shop-mixed` has 2 versions of 1 package.
- **Real build:** on 2026-12-28, `shop-clean` was built with Vite 8.4.6, React 19.3.1 and version 0.6.0 of the packages from npm. `tsc` gave 0 errors. Its 8 page tests passed in Chromium. The gate does not repeat it. The test file changed for version 1.0.0 and did not run in a browser since then.
