---
description: "Map of the docs-kit source folder."
tags: [agents, src]
timestamp: 2026-12-29T22:27:02Z
---

# src

**Bottom line:** `src/` holds one package: `ui_docs`. It reads a project and a built docs site, and it prints the sources of facts and the faults. It writes no file.

## Why

The skills hold a method. The package gives them the part that code can prove, so a skill does not guess a count, a link or a commit.

## How

| Package | What it does | Imports |
|---|---|---|
| `ui_docs` | The commands `sources` and `check` for a live docs site | none |

- **Tests:** the package keeps its `test_*.py` files next to its modules. The fixtures are in `plugins/docs-kit/tests/fixtures/`.
- **Fixtures:** `docs-orders` is a project with a right docs site, and `docs-faults` is the same site with 7 faults. `node_modules` holds the real facts of version 1.0.0 of the 3 libraries. `make facts` copies them, and `tests/test_marketplace.py` compares them with the fixtures of the 3 library plugins.
- **Alone:** the package imports no module of a library plugin ([ADR 0005](../../../docs/adr/0005-a-plugin-for-live-docs-in-each-library.md)).
