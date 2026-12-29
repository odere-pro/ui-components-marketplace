---
description: "The guide to the plugin astro-kit: nine skills and four commands to build an Astro app or a docs site with the @odere-pro components."
tags: [readme, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# astro-kit

Bottom line: astro-kit gives an agent 9 skills and 4 commands to build an Astro app or a docs site with the `@odere-pro` components. The skills read the facts of the installed version, so the advice fits the app.

## Install

```bash
claude plugin marketplace add odere-pro/ui-components-marketplace
claude plugin install astro-kit@ui-components-marketplace --scope project
```

The install also brings `design-principles` and `storybook-kit`, because the skills use both. A skill plans and reviews a screen with the first, and writes and tests stories with the second.

The app needs Astro 7, `@odere-pro/ui-components-kit-astro` and `@odere-pro/ui-components-kit-css`. The commands need Python 3.11 or newer and no package. The `python3` of macOS is 3.9, so install a newer one.

## Skills

| Skill | Use it to |
|---|---|
| [`astro-setup`](skills/astro-setup/README.md) | Install the packages, the theme, the language and the mode, and prove 1 component |
| [`astro-build`](skills/astro-build/README.md) | Pick 1 component and write it with its real props and its states |
| [`astro-compose`](skills/astro-compose/README.md) | Build a whole screen from a pattern, and join the events of its parts |
| [`astro-theme`](skills/astro-theme/README.md) | Change the `--ui-` variables for both modes, and compute the contrast |
| [`astro-check`](skills/astro-check/README.md) | Review a page and rank the faults. It changes no file before you pick |
| [`astro-test`](skills/astro-test/README.md) | Test a page with the build, a browser, the keyboard and both modes |
| [`astro-debug`](skills/astro-debug/README.md) | Go from a symptom to its cause |
| [`astro-upgrade`](skills/astro-upgrade/README.md) | Move the app to a new version of the packages |
| [`astro-docs`](skills/astro-docs/README.md) | Make or check a docs site that takes each fact from the code of a project |

Write `/astro-kit:astro-build` to start a skill by its name. The skills are for a person who builds an app. They are not for work on the components.

## Commands

| Command | What it gives |
|---|---|
| `python3 -m ui_astro.facts --root <app>` | The installed versions, the path of the facts, the theme imports, the language and the mode |
| `python3 -m ui_astro.audit --root <app>` | Each fault with a code, a path and a line |
| `python3 -m ui_astro.theme --root <app> --css <file>` | The contrast ratio of each colour pair in both modes |
| `python3 -m ui_astro.docs sources --root <project>` | Each source of facts for a docs site, with its count |
| `python3 -m ui_astro.docs check --site <dist>` | Each fault of a built docs site with a code, a page and a line |

Run each one with `PYTHONPATH=<plugin>/src`. They read files only. They open no network. Exit code 0 is a pass, 1 is a finding and 2 is bad input.

## Where the facts come from

A skill holds no list of props. It reads `node_modules/@odere-pro/ui-components-kit-astro/dist/facts/` of the app: first `index.md`, then only the files that it needs. If the package is not installed or has no facts, the skill says so and does not guess.

## Evals

The cases are in `evals/`. [docs/astro-evals.md](docs/astro-evals.md) holds the results of each version, the cases with no gain, the cost and the limits.

## Limits

- The plugin needs version 0.4.0 or newer of the packages, and `astro-docs` needs version 1.0.0. The tests use the facts of version 1.0.0.
- `audit` reads text. It does not open a page.
