---
description: "The evals of svelte-kit: what each case measures, how to run them, and what is not measured yet."
tags: [eval, svelte-kit, docs]
timestamp: 2026-12-25T13:30:00Z
---

# Evals of svelte-kit

Bottom line: no case has run with a model yet. The cases are written, and the tests of the repo check their form. A run costs money, so the owner says yes first.

## The cases

| Kind | Cases | What they measure |
|---|---|---|
| Trigger | 9: 1 for each skill, and a second one for `svelte-debug` in plain words | The model starts the skill for the request |
| Near case | 8: 1 for each skill | The model does not start the skill for a request about Svelte or the web alone |
| Behaviour | 15, in `evals/` | The skill does its work in a small app |
| Joined | 3, in `tests/evals/` of the repo | The skill also calls a skill of `design-principles` or `storybook-kit` |

The behaviour cases are the counterpart of the cases of the Astro plugin. 3 of them measure what is different in Svelte:

| Case | Fault or need |
|---|---|
| `svelte-build-content` | Content for the actions of a Card and an event of a Dialog. The old forms show no error |
| `svelte-debug-event` | An `on:confirm` that never runs, in a page with a green build |
| `svelte-debug-behaviour` | A form that keeps the values of the last record in the route `/orders/[id]` |

## Run them

1. Ask the owner.
2. Run `make evals PLUGIN=svelte-kit TAG=trigger`, and then `TAG=no-trigger`.
3. Run `make evals PLUGIN=svelte-kit TAG=behaviour SCAFFOLD=1`.
4. Run `make evals PLUGIN=joined SCAFFOLD=1 CASE='svelte-*'`.
5. Write the results here, with the model, the date, the number of runs and the cost.

## Limits

- The app of the cases has no installed Svelte, so no run can build a page.
- The first run can find a fault of a case, not only of a skill. Read each saved answer before you change a skill.
