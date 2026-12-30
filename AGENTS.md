---
description: "The goal, the hard rules, the commands and the map of this repo."
tags: [agents, root]
timestamp: 2026-12-23T12:00:00Z
---

# AGENTS.md: ui-components-marketplace

**Bottom line:** this repo is a public Claude Code marketplace. The components are in `odere-pro/ui-components-kit`. `make check` is the gate.

## Goal

The marketplace ships plugins for work on user interfaces:

- `astro-kit` teaches an agent to build an Astro app with the `@odere-pro` components.
- `svelte-kit` teaches an agent to build a Svelte or SvelteKit app with the same components. It is the counterpart of `astro-kit`.
- `react-kit` teaches an agent to build a React app with the same components.
- `design-principles` holds skills to design and review an interface. It works with any framework.
- `storybook-kit` holds skills, dated references and read-only commands for work on a Storybook.
- `docs-kit` holds the method to make, check and publish a live docs site in each of the 3 libraries ([ADR 0005](docs/adr/0005-a-plugin-for-live-docs-in-each-library.md)).

The shape of each plugin follows `odere-pro/agentic-dev-kit`.

## Hard rules

1. **Facts of a component live in its npm package.** A skill of `astro-kit` reads `node_modules/@odere-pro/ui-components-kit-astro/dist/facts/` of the app, and `svelte-kit` and `react-kit` read the package of their library in the same way. It holds no list of props, because the app can have another version ([ADR 0001](docs/adr/0001-own-repo-and-facts-in-the-packages.md)).
2. **The code of each plugin runs alone.** `PYTHONPATH=<plugin>/src python3 -m <package>` works when only that plugin folder exists. A plugin links to no file outside its folder.
   - `astro-kit`, `react-kit` and `svelte-kit` have the `dependencies` `design-principles` and `storybook-kit`. Their skills name the skills of the 2.
   - `docs-kit` has the `dependencies` `design-principles` and `astro-kit`. It names `svelte-kit` and `react-kit` only for an app of that library, and it holds no file and no prop of a library plugin.
   - `design-principles` and `storybook-kit` name no other plugin. `tests/test_marketplace.py` checks both rules.
   - `astro-kit`, `react-kit` and `svelte-kit` each hold a copy of the modules that read no page, such as `theme.py`. Change all 3 copies in 1 change. `tests/test_marketplace.py` compares them ([ADR 0003](docs/adr/0003-a-plugin-for-each-library-with-its-own-copy.md)).
3. **Code before model.** Code computes a contrast ratio, a count and a version. The model keeps the judgement.
4. **Plugin code uses the Python standard library only, and each module has a test.** It opens no network and makes no shell call. Each command reads files only.
5. **Test first.** Each test asserts an outcome and carries `@pytest.mark.req("<ID>")`. No network, no sleep, no unseeded randomness.
6. **No comments and no docstrings in Python.** A fact goes to the folder `AGENTS.md`. An open item goes to the folder `TODO.md`.
7. **Small code.** A module has 300 lines or less. A function has complexity 10 or less.
8. **Simplified Technical English** in every Markdown file.
9. **Each change of a plugin changes its version.** The version is in `plugin.json` and in `marketplace.json`, and the 2 are equal. Users get an update only when it changes.
   - `astro-kit`, `react-kit` and `svelte-kit` have the same major and minor number as the npm packages ([ADR 0004](docs/adr/0004-the-library-plugins-share-the-version-of-the-packages.md)).
10. **Git.** Commit only after `make check` is green. Add no AI attribution. Push only when the owner asks.
11. **Model evals cost money.** Write the eval cases, and ask the owner before a run.

## Commands

- `make setup`: install the test tools with uv.
- `make check`: the gate before every commit. CI runs it on each pull request and on `main`. It needs a clone of `odere-pro/agentic-dev-kit` next to this repo, or `DEVKIT=<path>`, because its lints check the plugins too.
- `make fmt`: format the Python code and apply the safe fixes of the lint.
- `make test`: run the tests with the coverage limit. `make check` runs them too.
- `make skill-new SPEC=<file>`: make a skill at the skill standard.
- `make skill-standard`: report each skill that is not at the standard.
- `make evals PLUGIN=<name>`: run the eval cases with a model. Ask the owner first. `PLUGIN=joined` runs the cases of `tests/evals/`, which load 2 plugins.
  - `KEEP=1` keeps the scaffold folder of each case after the run. Use it to read what a failed case wrote.
- `make picks PLUGIN=<name>`: ask a model which component it picks for the cases in `cases.json` of the facts, and print the hit rate and each miss. It is for the 3 library plugins, and 1 pass has 17 runs. Ask the owner first.
- `make facts`: copy the facts of the built `packages/astro`, `packages/react` and `packages/svelte` to the fixtures of the 3 plugins. It reads the clone `../ui-components-kit`, or `ASTRO_FACTS=<path>`, `REACT_FACTS=<path>` and `SVELTE_FACTS=<path>`. `make facts-astro`, `make facts-react` and `make facts-svelte` copy 1 of them. Run it after a component changes, and read each test that fails.
- The workflow `Sources` runs 1 time each month, and by hand on GitHub. It checks the age of the Storybook sources and runs `scripts/check_sources.py`. A lost page fails it. A page that refuses the request is `not proven`.
- `make tag`: tag each plugin at its manifest version. Only the owner pushes a tag.
- `make site-facts`: write the facts of the live docs site to `site/src/data`. `make site` also builds the site to `site/dist`. Run `npm ci` in `site` first.

## Map

| Path | What it holds |
|---|---|
| `.claude-plugin/marketplace.json` | The list of the plugins |
| `plugins/<name>/` | One plugin: `skills`, `evals`, `references`, `src` with the code and its tests, and `tests/fixtures` |
| `docs/adr/` | The architecture decisions |
| `tests/` | Tests of the marketplace as a whole. `tests/evals/` holds the eval cases that load 2 plugins, because a case in a plugin can load only that plugin |
| `scripts/check_sources.py` | Asks each source address of `storybook-kit` and `design-principles` if it still answers. It opens the network, so it is not in a plugin and not in the gate |
| `site/` | The live docs site of this repository, in Astro. `site/live-docs.toml` is its spec |
| `scripts/site_facts.py` | Writes the data files of the site from the marketplace, the plugins, the Makefile, the README and `docs/adr` |
| `scripts/pick_evals.py` | Writes the cases of `make picks` into a copy of a plugin, with no `cases.json` in it, and reads the result |
| `devkit.toml` | The settings of the lints |

## Context layers

Read the layers in order, and stop at the first file that answers.

| Layer | What | Where | When |
|---|---|---|---|
| L0 | The hard rules of this repo | `AGENTS.md` | Always, at the start of a task |
| L1 | The standing rules of `house-rules` | The session hook of the plugin prints them | Always |
| L2 | The rules of one folder | The `AGENTS.md` of each folder, such as `plugins/storybook-kit/src/AGENTS.md` | Before a change in that folder |
| L3 | The decisions | `docs/adr` | Only when L0 to L2 do not answer |
| L4 | The skills | `plugins/storybook-kit/skills` and the skills of the other plugins | Only when a step needs the procedure |
