---
description: "Decision record: the plugins have their own repo again, ui-components-marketplace, and the components stay in ui-components-kit."
tags: [adr, docs]
timestamp: 2026-12-24T02:00:00Z
---

# ADR 0002: The plugins leave the component repo

**Status:** accepted, 2026-12-24. The owner chose 2 repos. This record changes the name in [ADR 0001](0001-own-repo-and-facts-in-the-packages.md) and keeps its decision.

## Context

On 2026-12-23 the component library moved into the repo of the plugins, `ui-components-kit`. The owner wants the library and the marketplace apart. An install of a plugin copied the whole library, about 60 MB, for about 1 MB of plugins.

## Options

1. The plugins move to a new repo. The library keeps its repo, its address and its Storybook.
2. The library moves to a new repo. Its open pull requests, its Storybook address and its package links then change.
3. One repo holds both.

## Decision

Option 1.

- `odere-pro/ui-components-marketplace` holds the marketplace and the plugins, with the gate `make check`.
- `odere-pro/ui-components-kit` holds the components for Astro, later for Svelte and React, and their Storybooks.
- The history of this repo is the history of the plugins only.

## Consequences

- A change of the component facts needs 2 pull requests: one for the component, then one for the fixture and the skill. `make facts` copies the facts.
- No check of the library sees a plugin that breaks. The tests of `astro-kit` find it after `make facts`.
- A user of the old address adds the new marketplace and installs the plugins again.
