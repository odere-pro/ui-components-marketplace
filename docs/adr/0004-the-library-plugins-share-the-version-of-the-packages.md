---
description: "Decision record: the plugins of the component libraries have the same major and minor version as the npm packages."
tags: [adr, docs]
timestamp: 2026-12-25T18:00:00Z
---

# ADR 0004: The library plugins share the version of the packages

**Status:** accepted, 2026-12-25. The owner chose the names of the packages and 1 version for the components and their plugins.

## Context

`astro-kit` and `svelte-kit` tell an agent how to use the component packages. The packages and the plugins had versions with no relation. The versions did not show which plugin fits which package. The packages also got new names, `@odere-pro/ui-components-kit-<name>`, and the first version on npm is 0.4.0.

## Options

1. Each plugin keeps its own version.
2. The plugins have the same version as the packages, with each number equal.
3. The plugins have the same major and minor number. The patch number is their own.

## Decision

Option 3.

- `astro-kit` and `svelte-kit` start at 0.4.0 with the packages.
- After each minor or major release of the packages, both plugins take the new facts and the same 2 numbers.
- A correction of 1 plugin changes only its patch number.
- `design-principles` and `storybook-kit` do not need the packages, so they keep their own versions.

## Consequences

- `tests/test_marketplace.py` fails when the library plugins have a different major or minor number.
- `react-kit` follows the same rule since 2026-12-27. It starts at 0.6.0, the first version of the React package.
- No test compares the plugins with npm, because the tests open no network. The release guide of `odere-pro/ui-components-kit` holds that step.
- Option 2 makes a release of the packages necessary for each correction of a skill.
