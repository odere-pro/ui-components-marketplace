---
description: "Map of the docs-kit source folder."
tags: [agents, src]
timestamp: 2026-12-29T22:27:02Z
---

# src

**Bottom line:** `src/` holds one package: `ui_docs`. It reads a project, a spec file and a built docs site, and it prints the sources of facts and the faults. It writes no file.

## Why

The skills hold a method. The package gives them the part that code can prove, so a skill does not guess a count, a link or a commit.

## How

| Package | What it does | Imports |
|---|---|---|
| `ui_docs` | The commands `sources`, `spec`, `blocks`, `check` and `pages` for a live docs site | none |

- **Tests:** the package keeps its `test_*.py` files next to its modules. The fixtures are in `plugins/docs-kit/tests/fixtures/`.
- **Fixtures:** each one is a folder of `plugins/docs-kit/tests/fixtures/`.
  - `docs-orders` is a project with its spec file `web/live-docs.toml` and a right docs site in `web/dist`.
  - `docs-faults` is the same site with 7 faults of facts. `docs-shape-faults` is the same site with 4 faults of shape: a wrong order, no progress bar, 1 side column and an `h1` in each part.
  - The 3 home pages are made by hand from the marks of `kit-pages`, in the thread of the spec. A build of a real site proves the checks in the verification of a release.
  - `pages-ready`, `pages-faults` and `pages-other-use` hold only a workflow and the files of the publish set-up. A test copies `docs-orders` and puts 1 of them on top.
  - `docs-site-source` holds only the Astro source of the pages of `docs-orders`. The scaffolds of the 2 publish eval cases put it on top of `docs-orders`.
  - The source builds with version 1.0.0 of the packages, and its build passes `check` with the spec. No test builds it, because a build needs npm.
  - `git-remotes.txt` holds the forms of a remote address. They look like personal data, so they stay in the fixtures.
  - `node_modules` holds the real facts of version 1.0.0 of the 3 libraries. `make facts` copies them, and `tests/test_marketplace.py` compares them with the fixtures of the 3 library plugins.
- **Pages of the kit:** `kit-pages/<library>/` holds the home page and 1 document page of the example `Examples/Live docs` of `odere-pro/ui-components-kit`, for Astro, React and Svelte.
  - Built on 2026-12-29 with version 1.0.0 of the packages from npm, Astro 7.5.2, SvelteKit 3.7.0 with Svelte 5.63.0, and React 19.3.1 with Vite 8.4.4.
  - The example files are not in the packages. They came from the kit branch at commit `b39bfdcb`, and only their import paths changed.
  - Trimmed: no comment, no content of an `svg` or a `script`, no `style` element, and 1 line for each block element. No class and no attribute of a component changed.
  - The 3 libraries draw the same 831 marks in the same order. `test_kit_pages.py` compares them. Read a class or an attribute for a new check from these pages, and do not guess one.
  - The example is not a right site for this plugin: it has 6 parts, a part end with links, and the titles "Reference" and "Questions".
- **Alone:** the package imports no module of a library plugin ([ADR 0005](../../../docs/adr/0005-a-plugin-for-live-docs-in-each-library.md)).
