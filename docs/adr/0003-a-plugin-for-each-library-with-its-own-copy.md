---
description: "Decision record: each component library has its own plugin, and the plugins hold equal copies of the modules that they share."
tags: [adr, docs]
timestamp: 2026-12-25T13:30:00Z
---

# ADR 0003: A plugin for each library, with its own copy of the shared code

**Status:** proposed, 2026-12-25. The owner asked for `svelte-kit` as the counterpart of `astro-kit`. The copy of the code is the choice of this record.

## Context

`svelte-kit` needs the same 3 commands as `astro-kit`. Of the modules, 13 do not depend on the framework: the reader of the packages, the CSS cascade and the contrast. The code of a plugin runs when only its own folder exists, so `svelte-kit` cannot import a module of `astro-kit`.

## Options

1. Each plugin holds its own copy, and a test compares the copies.
2. A new plugin holds the shared code, and both plugins depend on it.
3. 1 plugin holds the skills for all frameworks.

## Decision

Option 1.

- `tests/test_marketplace.py` compares the 13 modules and ignores the names of the library.
- The modules that read a page are different in each plugin. Each plugin has its own codes: `AK-` for Astro, `RK-` for React and `SV-` for Svelte.
- Option 2 fails the rule that each plugin runs alone. A command then needs the path of a second plugin.
- Option 3 puts the text of 3 frameworks into 1 skill. An agent then reads 2 parts that do not fit the app.

## Consequences

- A correction of a shared module changes each library plugin and its version in 1 pull request. The test fails when 1 of them is absent.
- `react-kit` adds a third copy. Then compare the 3 options again.

## The third copy

On 2026-12-27, `react-kit` added the third copy, and this section compares the options again. Option 1 stays.

- The reasons against the options 2 and 3 do not depend on the count of the plugins.
- The 13 modules fit React with no change, except for the names and 1 file ending. So a third copy needs no new code.
- The cost is 1 more file for each correction. The test names the copy that is different.
