---
description: "The marketplace of plugins to design, build, test and debug user interfaces."
tags: [readme, root]
timestamp: 2026-12-23T12:00:00Z
---

# ui-components-marketplace

A Claude Code marketplace with 6 plugins for work on user interfaces. Add the marketplace, then install the plugins that you need.

## Plugins

| Plugin | What it gives |
|---|---|
| `astro-kit` | Skills to build an Astro app with the `@odere-pro` components: set up, build, compose, theme, check, test, debug and upgrade. 1 more skill makes a docs site from the code of a project. It brings `design-principles` and `storybook-kit` |
| `svelte-kit` | The same for a Svelte or SvelteKit app: set up, build, compose, theme, review, test, debug and upgrade. It brings `design-principles` and `storybook-kit` |
| `react-kit` | The same for a React app: set up, build, compose, theme, review, test, debug and upgrade. It brings `design-principles` and `storybook-kit` |
| `docs-kit` | Skills to make, check and publish a live docs site for any repository, with Astro, Svelte or React. It brings `design-principles` and `astro-kit` |
| `design-principles` | Skills to design and review an interface, with a source for each principle. For any framework |
| `storybook-kit` | Skills to set up, design, write, test, debug, audit, upgrade and extend a Storybook |

## Status

5 plugins are ready. `docs-kit` is new, and its skills come with its next version. The Astro and Svelte packages are on npm since version 0.4.0, and the React package since version 0.6.0. The plugin of each library reads the facts of the installed version.

## Install

```bash
claude plugin marketplace add odere-pro/ui-components-marketplace
claude plugin install astro-kit@ui-components-marketplace --scope project
```

For a Svelte or SvelteKit app, use `svelte-kit`:

```bash
claude plugin install svelte-kit@ui-components-marketplace --scope project
```

For a React app, use `react-kit`:

```bash
claude plugin install react-kit@ui-components-marketplace --scope project
```

Each of the 3 needs `design-principles` and `storybook-kit`, and the command installs all 3.

For a live docs site of a repository, use `docs-kit`. It needs `design-principles` and `astro-kit`, and the command installs them:

```bash
claude plugin install docs-kit@ui-components-marketplace --scope project
```

`design-principles` and `storybook-kit` work alone and with any framework. To install only one of them, use its name:

```bash
claude plugin install design-principles@ui-components-marketplace --scope project
claude plugin install storybook-kit@ui-components-marketplace --scope project
```

If you installed `storybook-kit` from the marketplace `agentic-dev-kit` before, remove it first. Claude Code loads both with no warning, and the older skills can run:

```bash
claude plugin uninstall storybook-kit@agentic-dev-kit --scope project
```

To remove a plugin, uninstall it. The second command removes `design-principles` and `storybook-kit`, if the plugin brought them:

```bash
claude plugin uninstall astro-kit@ui-components-marketplace --scope project
claude plugin prune --scope project
```

The plugin code uses the Python standard library only. It runs from the plugin folder and needs no install. It needs `python3` 3.11 or later. The `python3` that macOS gives is older, so install a newer one there.

Updates are off by default for a marketplace that you add. Run `claude plugin marketplace update ui-components-marketplace` to get a new version, or turn on the automatic update of the marketplace in `/plugin`.

## The components

The components come from npm, for example `@odere-pro/ui-components-kit-astro`, `@odere-pro/ui-components-kit-react` or `@odere-pro/ui-components-kit-svelte`. Their source and their Storybook are in the repo `odere-pro/ui-components-kit`. Each package holds the facts of its components, and the plugin of the library reads the facts of the version that your app has.

## Develop

Clone `odere-pro/agentic-dev-kit` next to this repo, because its lints check the plugins too. Then run:

```bash
make setup
make check
```

Read [AGENTS.md](AGENTS.md) for the rules.

## Licence

MIT. See [LICENSE](LICENSE).
