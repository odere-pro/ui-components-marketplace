---
description: "The guide to the plugin react-kit: eight skills and three commands to build a React app with the @odere-pro components."
tags: [readme, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# react-kit

Bottom line: react-kit gives an agent 8 skills and 3 commands to build a React app with the `@odere-pro` components. The skills read the facts of the installed version, so the advice fits the app.

## The needed version

This section is the only place that names the needed versions. Change it here after each release.

- **React:** 19, for `react` and for `react-dom`. The facts of the library are the source.
- **The packages:** `@odere-pro/ui-components-kit-react` and `@odere-pro/ui-components-kit-css`. The React package is not published yet, so the plugin has no use for an app before its first release.
- **The facts of the tests:** version 0.6.0, from a trial build. Copy them again from the released package.
- **Python:** 3.11 or newer, and no Python package. The `python3` of macOS is 3.9, so install a newer one.

## Install

```bash
claude plugin marketplace add odere-pro/ui-components-marketplace
claude plugin install react-kit@ui-components-marketplace --scope project
```

The install also brings `design-principles` and `storybook-kit`, because the skills use both. A skill plans and reviews a screen with the first, and writes and tests stories with the second.

A framework is not necessary. The skills work for an app of Vite alone, and for an app that renders on a server.

## Skills

| Skill | Use it to |
|---|---|
| [`react-setup`](skills/react-setup/README.md) | Install the packages, the theme, the language and the mode, and prove 1 component |
| [`react-build`](skills/react-build/README.md) | Pick 1 component and write it with its real props, content, events and states |
| [`react-compose`](skills/react-compose/README.md) | Build a whole screen from a pattern, and join its parts with state and events |
| [`react-theme`](skills/react-theme/README.md) | Change the `--ui-` variables for both modes, and compute the contrast |
| [`react-review`](skills/react-review/README.md) | Review a page and rank the faults. It changes no file before you pick |
| [`react-test`](skills/react-test/README.md) | Test a page with the type check, a browser, the keyboard and both modes |
| [`react-debug`](skills/react-debug/README.md) | Go from a symptom to its cause |
| [`react-upgrade`](skills/react-upgrade/README.md) | Move the app to a new version of the packages |

Write `/react-kit:react-build` to start a skill by its name. The skills are for a person who builds an app. They are not for work on the components.

## Commands

| Command | What it gives |
|---|---|
| `python3 -m ui_react.facts --root <app>` | The installed versions, the path of the facts, the theme imports, the language and the mode |
| `python3 -m ui_react.audit --root <app>` | Each fault with a code, a path and a line |
| `python3 -m ui_react.theme --root <app> --css <file>` | The contrast ratio of each colour pair in both modes |

Run each one with `PYTHONPATH=<plugin>/src`. They read files only. They open no network. Exit code 0 is a pass, 1 is a finding and 2 is bad input.

## A green build proves little

React drops an event with wrong capitals and content for a place that a part does not have. The page shows no error, and `vite build` stays green, also with a wrong prop. The type check finds most of these faults. It does not find a `value` with no `onChange`, a `slot` attribute or a variable in a quoted text. `audit` finds all 3. [The table of the checks](skills/react-build/references/syntax.md) tells which check finds which fault.

## Where the facts come from

A skill holds no list of props. It reads `node_modules/@odere-pro/ui-components-kit-react/dist/facts/` of the app: first `index.md`, then only the files that it needs. If the package is not installed or has no facts, the skill says so and does not guess.

## Evals

The cases are in `evals/`. [docs/react-evals.md](docs/react-evals.md) says what they measure, and it has the results and the cost of the first run.

## Limits

- `audit` reads text. It does not open a page.
- `audit` follows no value from 1 component file to another one.
