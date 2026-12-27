---
description: "The guide to the plugin svelte-kit: eight skills and three commands to build a Svelte or SvelteKit app with the @odere-pro components."
tags: [readme, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# svelte-kit

Bottom line: svelte-kit gives an agent 8 skills and 3 commands to build a Svelte or SvelteKit app with the `@odere-pro` components. The skills read the facts of the installed version, so the advice fits the app.

## Install

```bash
claude plugin marketplace add odere-pro/ui-components-marketplace
claude plugin install svelte-kit@ui-components-marketplace --scope project
```

The install also brings `design-principles` and `storybook-kit`, because the skills use both. A skill plans and reviews a screen with the first, and writes and tests stories with the second.

The app needs Svelte 5.57 or newer, `@odere-pro/ui-components-kit-svelte` and `@odere-pro/ui-components-kit-css`. SvelteKit is not necessary. The commands need Python 3.11 or newer and no package. The `python3` of macOS is 3.9, so install a newer one.

## Skills

| Skill | Use it to |
|---|---|
| [`svelte-setup`](skills/svelte-setup/README.md) | Install the packages, the theme, the language and the mode, and prove 1 component |
| [`svelte-build`](skills/svelte-build/README.md) | Pick 1 component and write it with its real props, snippets, events and states |
| [`svelte-compose`](skills/svelte-compose/README.md) | Build a whole screen from a pattern, and join its parts with state and events |
| [`svelte-theme`](skills/svelte-theme/README.md) | Change the `--ui-` variables for both modes, and compute the contrast |
| [`svelte-review`](skills/svelte-review/README.md) | Review a page and rank the faults. It changes no file before you pick |
| [`svelte-test`](skills/svelte-test/README.md) | Test a page with the type check, a browser, the keyboard and both modes |
| [`svelte-debug`](skills/svelte-debug/README.md) | Go from a symptom to its cause |
| [`svelte-upgrade`](skills/svelte-upgrade/README.md) | Move the app to a new version of the packages |

Write `/svelte-kit:svelte-build` to start a skill by its name. The skills are for a person who builds an app. They are not for work on the components.

The name of the plugin is short for "the kit for Svelte". It is not the framework SvelteKit. `svelte-review` has its name because `svelte-check` is the type check of the Svelte tools.

## Commands

| Command | What it gives |
|---|---|
| `python3 -m ui_svelte.facts --root <app>` | The installed versions, the path of the facts, the theme imports, the language and the mode |
| `python3 -m ui_svelte.audit --root <app>` | Each fault with a code, a path and a line |
| `python3 -m ui_svelte.theme --root <app> --css <file>` | The contrast ratio of each colour pair in both modes |

Run each one with `PYTHONPATH=<plugin>/src`. They read files only. They open no network. Exit code 0 is a pass, 1 is a finding and 2 is bad input.

## A green build proves little

Svelte drops a wrong snippet, an event in the old form and a wrong `bind:` with no error on the page. `vite build` stays green, also with a wrong prop. `svelte-check` finds most of these faults, if the app has it. `audit` needs no installed tool, and it names the right form. [The table of the checks](skills/svelte-build/references/syntax.md) tells which check finds which fault.

## Where the facts come from

A skill holds no list of props. It reads `node_modules/@odere-pro/ui-components-kit-svelte/dist/facts/` of the app: first `index.md`, then only the files that it needs. If the package is not installed or has no facts, the skill says so and does not guess.

## Evals

The cases are in `evals/`. [docs/svelte-evals.md](docs/svelte-evals.md) says what they measure. It also has the results of the first run with a model.

## Limits

- The plugin needs version 0.4.0 or newer of the packages. The tests use the facts of a trial build of version 0.6.0.
- `audit` reads text. It does not open a page.
