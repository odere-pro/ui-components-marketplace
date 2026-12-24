---
description: "The marketplace of plugins to design, build, test and debug user interfaces."
tags: [readme, root]
timestamp: 2026-12-23T12:00:00Z
---

# ui-components-marketplace

A Claude Code marketplace with 3 plugins for work on user interfaces. Add the marketplace, then install the plugins that you need.

## Plugins

| Plugin | What it gives |
|---|---|
| `astro-kit` | Skills to build an Astro app with the `@odere-pro` components: set up, build, compose, theme, check, test, debug and upgrade. It brings the other 2 plugins |
| `design-principles` | Skills to design and review an interface, with a source for each principle. For any framework |
| `storybook-kit` | Skills to set up, design, write, test, debug, audit, upgrade and extend a Storybook |

## Status

The 3 plugins are ready. The components are not on npm yet, so `astro-kit` has no package to read until their first release.

## Install

```bash
claude plugin marketplace add odere-pro/ui-components-marketplace
claude plugin install astro-kit@ui-components-marketplace --scope project
```

`astro-kit` needs the other 2 plugins, and this command installs all 3. `design-principles` and `storybook-kit` work alone and with any framework. To install only one of them, use its name:

```bash
claude plugin install design-principles@ui-components-marketplace --scope project
claude plugin install storybook-kit@ui-components-marketplace --scope project
```

If you installed `storybook-kit` from the marketplace `agentic-dev-kit` before, remove it first. Claude Code loads both with no warning, and the older skills can run:

```bash
claude plugin uninstall storybook-kit@agentic-dev-kit --scope project
```

The plugin code uses the Python standard library only. It runs from the plugin folder and needs no install. It needs `python3` 3.11 or later. The `python3` that macOS gives is older, so install a newer one there.

Updates are off by default for a marketplace that you add. Run `claude plugin marketplace update ui-components-marketplace` to get a new version, or turn on the automatic update of the marketplace in `/plugin`.

## The components

The components come from npm, for example `@odere-pro/astro`. Their source and their Storybook are in the repo `odere-pro/ui-components-kit`. Each package holds the facts of its components, and `astro-kit` reads the facts of the version that your app has.

## Develop

Clone `odere-pro/agentic-dev-kit` next to this repo, because its lints check the plugins too. Then run:

```bash
make setup
make check
```

Read [AGENTS.md](AGENTS.md) for the rules.

## Licence

MIT. See [LICENSE](LICENSE).
