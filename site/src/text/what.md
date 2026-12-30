---
description: "The text of section 1.1 of the live docs site: what the plugins do for an agent."
tags: [reference, docs]
timestamp: 2026-12-30T11:10:00Z
---

The plugins teach a coding agent to work on a user interface with the `@odere-pro` components. A skill gives the agent the steps, and the code of the plugin gives it the facts.

- `astro-kit`, `svelte-kit` and `react-kit` build an app in their library. They read the facts of the npm package that the app has installed, so the advice fits that version.
- `design-principles` designs and reviews a screen in any framework. Each principle has a primary source.
- `storybook-kit` sets up, writes, tests and audits a Storybook.
- `docs-kit` makes, checks and publishes a live docs site, such as this one.

Code computes each contrast ratio, count and version. The model keeps the judgement. The plugin code uses the Python standard library only, opens no network and makes no shell call.
