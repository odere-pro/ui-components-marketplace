---
description: "Decision record: 1 plugin makes, checks and publishes a live docs site in each component library, and it holds component names but no props."
tags: [adr, docs]
timestamp: 2026-12-29T22:27:02Z
---

# ADR 0005: A plugin for live docs in each library

**Status:** accepted, 2026-12-29. The owner asked for skills that make a live docs site for any repository in one shot and publish it. Astro is the default library.

## Context

`astro-kit` had the skill `astro-docs` and the command `docs`. The skill was for Astro only, and it did not publish the site. A rebuild of 1 site with it passed 104 browser tests and the command `docs check`. The owner then found 8 faults of the idea on the live site. Examples are 1 page for each part and a commands table with no copy control.

The method of a live docs site does not depend on the library. The method is the thread of the parts, the spec file, the blocks, the checks and the publish steps. The checks read built HTML, and the 3 libraries draw the same classes and attributes.

## Options

1. Each library plugin gets its own docs skill and its own copy of the code, as [ADR 0003](0003-a-plugin-for-each-library-with-its-own-copy.md) does for the other modules.
2. 1 new plugin, `docs-kit`, holds the method for all 3 libraries.
3. The skill stays in `astro-kit` and gets the 2 other libraries.

## Decision

Option 2.

- `docs-kit` has 3 skills: `live-docs` makes the site, `live-docs-check` reports its faults and `live-docs-publish` puts it on GitHub Pages.
- The package `ui_docs` holds the commands. It reads the spec file, the built pages and the workflow. It imports no module of a library plugin, so it runs alone.
- `docs-kit` holds the name of each component of a block. It holds no prop. A skill reads each prop from the facts of the library that the app has ([ADR 0001](0001-own-repo-and-facts-in-the-packages.md)).
- If the installed facts have a pattern for live docs, that pattern wins over the list of blocks.
- `docs-kit` depends on `design-principles` and `astro-kit`, because Astro is the default. Its skills name `svelte-kit` and `react-kit` only for an app of that library, and they say what to do when the plugin is not installed.
- `astro-docs` and the command `docs` leave `astro-kit`.
- Option 1 gives 3 copies of 3 skills, and a rule of the thread then has 3 homes.
- Option 3 puts the publish steps and 2 other libraries into the Astro plugin.

## Consequences

- Hard rule 2 has a fourth plugin with `dependencies`. `tests/test_marketplace.py` holds the map.
- `docs-kit` has its own version. [ADR 0004](0004-the-library-plugins-share-the-version-of-the-packages.md) is for the 3 library plugins only.
- A change of the markup of a component can break a shape check. The fixtures hold trimmed pages from a real build of each library, and their folder record names the version.
- A user of Svelte or React installs `docs-kit` and gets `astro-kit` too. Its skills start only for an Astro app, so they do not get in the way.
