---
description: "Decision record: the marketplace has its own repo, and the component packages hold the facts of the components."
tags: [adr, docs]
timestamp: 2026-12-23T12:00:00Z
---

# ADR 0001: The marketplace has its own repo, and the packages hold the component facts

**Status:** accepted, 2026-12-23.

## Context

An agent that builds a page does not know the props of the components. It guesses them, or it writes plain HTML. An app can stay on an old version of the components, and advice of a newer version is then wrong. Claude Code installs a plugin from a marketplace, which is a list in a git repo. The owner wants npm to hold the components only.

## Options

1. The plugins are in the repo of the components. The first install then copies the whole component repo.
2. Each plugin is an npm package. Each release then has 2 parts in a fixed order.
3. The plugins have their own repo, with the shape of `agentic-dev-kit`. The component packages hold the facts.

## Decision

Option 3.

- This repo holds the marketplace `ui-components-kit` and its plugins. It has one gate, `make check`.
- The build of `@odere-pro/ui-components-kit-astro` writes `dist/facts/`: an index, a file for each component, a file for each pattern, and the theme. A skill of `astro-kit` reads them from the installed package.
- `design-principles` and `storybook-kit` do not need the components.
- `storybook-kit` moves here from `agentic-dev-kit`, because it is work on a user interface.
- The lints of `agentic-dev-kit` check this repo from a clone next to it. This repo holds no copy of them.

## Consequences

- A change of a component changes its facts in the same release, and no plugin changes.
- A change of the shape of `dist/facts/` can break `astro-kit`. The plugin tests run on a copy of the facts in `tests/fixtures`.
- A contributor needs 2 clones to run `make check`.
