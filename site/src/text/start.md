---
description: "The text of section 2.2 of the live docs site: how a request starts a skill."
tags: [reference, docs]
timestamp: 2026-12-30T11:10:00Z
---

A skill starts when a request matches the description of the skill. Name the job in plain words, and name the framework when the app has one. The table of the skills in part 4 gives the description of each skill.

| Request | The skill that starts |
| --- | --- |
| "Add the @odere-pro components to this Astro app" | `astro-kit:astro-setup` |
| "Review this Svelte page" | `svelte-kit:svelte-review` |
| "Does this colour pair pass WCAG?" | `design-principles:design-colour` |
| "Make live docs for this repository" | `docs-kit:live-docs` |

You can also type the name of a skill as a slash command, such as `/docs-kit:live-docs`.
