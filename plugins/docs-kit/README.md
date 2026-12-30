---
description: "The guide to the plugin docs-kit: skills and commands to make, check and publish a live docs site with the @odere-pro components."
tags: [readme, docs-kit]
timestamp: 2026-12-29T22:27:02Z
---

# docs-kit

Bottom line: docs-kit gives an agent the method to make a live docs site for any repository, to check it and to publish it. Each fact of the site comes from the code of the project.

## Install

```bash
claude plugin marketplace add odere-pro/ui-components-marketplace
claude plugin install docs-kit@ui-components-marketplace --scope project
```

The install also brings `design-principles` and `astro-kit`, because Astro is the default library of a site.

The commands need Python 3.11 or newer and no package. The `python3` of macOS is 3.9, so install a newer one.

## Skills

| Skill | Use it to |
|---|---|
| [`live-docs`](skills/live-docs/README.md) | Make a docs site in one shot, or add or change 1 part. Each fact comes from the code of the project |
| [`live-docs-check`](skills/live-docs-check/README.md) | Check a site against its spec file, the shape and the facts. It reports and changes no file |
| [`live-docs-publish`](skills/live-docs-publish/README.md) | Publish the site to GitHub Pages, with 1 question to the owner |

Ask in your own words. The request starts the skill.

## Commands

| Command | What it gives |
|---|---|
| `python3 -m ui_docs sources --root <project>` | Each source of facts for a docs site, with its count |
| `python3 -m ui_docs spec --file <live-docs.toml> --root <project>` | Each fault of the spec file against the fixed thread |
| `python3 -m ui_docs blocks --root <app>` | The closed list of blocks, and each component that the installed facts do not have |
| `python3 -m ui_docs check --site <dist> --spec <live-docs.toml>` | Each fault of a built docs site with a code, a page and a line |
| `python3 -m ui_docs pages --root <project>` | Each fault of the set-up for GitHub Pages |

Run each one with `PYTHONPATH=<plugin>/src`. They read files only. They open no network. Exit code 0 is a pass, 1 is a finding and 2 is bad input.

## Where the facts come from

A skill holds no list of props. It reads the facts of the library package that the app has, such as `node_modules/@odere-pro/ui-components-kit-astro/dist/facts/`.

## Evals

The cases are in `evals/`. [docs/docs-evals.md](docs/docs-evals.md) holds the results of each version.

## Limits

- The plugin holds the name of each component, and no prop. A skill reads each prop from the facts of the installed packages.
- The skill needs version 1.0.0 or newer of the packages.
- Kit 1.0.0 has 8 gaps that a site fills with local code. The reference `mistakes.md` of `live-docs` lists them.
