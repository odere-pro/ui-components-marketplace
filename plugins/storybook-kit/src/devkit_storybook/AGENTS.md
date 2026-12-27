---
description: "Storybook checks: the commands facts, audit, states and sources."
tags: [agents, devkit_storybook]
timestamp: 2026-12-22T12:00:00Z
---

# devkit_storybook

**Bottom line:** This package has four commands: `facts`, `audit`, `states` and `sources`. Each one reads files only, prints plain text and exits 0 on pass, 1 on a finding and 2 on bad input.

## Why

A model guesses the version, the framework and the addons of a project. Code reads them. The rules are data, so a new Storybook release changes a table and not the program.

## How

| File | What it holds |
|---|---|
| `jstext.py` | `Source`: the text of one file, the `code` without comments, and the `mask` that also has empty strings. `blocks`, `elements`, `fields` and `quoted` read an object or an array. Each one keeps the offsets, so a line number stays correct |
| `files.py` | `tree`: the files under the root without build folders and packages. `BadInput` is the error for exit 2 |
| `packages.py` | `version`, `mismatches` and `declared_names`: installed and declared packages, from the package folder up to the root. `OWN_VERSION` names the packages that do not follow the version of `storybook` |
| `books.py` | `Storybook` and `find`. `framework`, `addons`, `story_globs` and `story_roots` read the main file |
| `record.py` | `compare`: the Storybook version against the version in `references/sources.toml` |
| `project_rules.py` | `project_rules`: the rule files and the skills of the project that a reader must open |
| `facts.py` | The command `facts` |
| `rule.py` | `Rule`, `Hit`, `Finding` and `run`. A rule has a pattern, a check of one file, or a scan of the project |
| `project.py` | `Project`: the file sets of one Storybook, such as `story`, `preview`, `package` and `vitest setup` |
| `csf.py` | The checks of story files: the title, the exports, `play` and the `a11y` level |
| `imports.py` | `Resolver`: the files that a story reaches through a path, an alias or an index file |
| `components.py` | `components` and `coverage`: the component files and the story files that import each one |
| `rules_upgrade.py` | The rules `UP-01` to `UP-22`: what Storybook 11 removed, changed or deprecated |
| `rules_quality.py` | The rules `QA-01` to `QA-15` |
| `guide.py` | The seven items of the Storybook Guide page, as `done` or `open` |
| `audit.py` | The command `audit`, with `--only upgrade` or `--only quality` |
| `literals.py` | `literal`, `union` and `value_span`: a literal value, the values of a closed type, and the end of a value in a type |
| `typefiles.py` | `TypeFiles.find`: the declaration of a type or a const, through an import, a re-export, an alias, a linked package and an installed package |
| `values.py` | `reference`: the object that a path such as `card.samples.small` names, also through a call such as `define({ ... })` or a `const { samples } = card`. `expression`: the value of a path, which can be no object |
| `schema.py` | `inferred`, `members` and `values_of`: the props of a type that comes from a schema object, such as `z.infer<typeof card>`. A spread and a shared prop lead to their own file. A spread that code cannot follow goes to `other props not read` |
| `bodies.py` | `Body`: the members of a type from its interfaces, its `extends` list, its joined types and its schema. A part that code cannot read goes to `more` |
| `props.py` | `units`: the components of one file, with the closed values and the default of each prop |
| `storyargs.py` | `read`: the component of the meta, and the args of each story or the reason why code cannot read them |
| `states.py` | The command `states` |
| `citations.py` | `claims` and `cites`: the list items and the table rows of a Markdown file, with their cites |
| `sources.py` | The command `sources`, with the codes `SC-01` to `SC-06` |

- **Requirements:** `SK-01` text reader, `SK-02` facts, `SK-03` upgrade rules, `SK-04` quality rules, `SK-05` audit output and guide, `SK-06` sources. `SK-07` is the command `states`, and `SK-18` is the texts of the plugin. `SK-10` to `SK-17` are the example of each skill.
- **Exit code:** a root with no Storybook is a finding for `facts` and `audit`, so both exit 1.
- **Age of a source:** `SC-06` runs only with `--today`. `make lint-sources` does not give it, because a gate that depends on the date fails with no change of the code. A monthly job of the marketplace runs it.
- **Proof of a value:** `states` counts a story only when its meta names the component. The arg must then be a literal, or the prop is absent and has a literal default. A `render`, a spread, a `mapping` or a later change of the args stops the proof.
- **`none` and `not proven`:** `none` says that code read each story of the component, and no story has the value. `not proven` says that code cannot read one of them.
- **A boolean with no default:** its second value is `false or unset`, because code cannot tell if the component treats them alike.
- **What `states` cannot see:** a decorator or an addon that changes the args, and a value that a helper function gives. A type that a function computes, such as `VariantProps<typeof x>`, is not read.
- **Where `states` finds a type:** a named import comes first, then a declaration, then an `export *`. In another file, only an exported name counts. In a linked workspace package, the source comes before the build.
- **Framework before the first setup:** without a main file, `facts` takes the framework from `package.json`, if exactly 1 package is a framework.
- **Context files:** a file that exports only a `...Provider` or a `...Context` and calls `createContext` is not a component. It has no look, so it needs no story.
- **Output:** paths relative to the root, in a stable order. No absolute path and no time.
- **Storybook folder:** a folder with a main file. A `package.json` with `storybook` counts only when no folder with a main file is below it.
- **Config folder:** `.storybook`, or the folder that a script gives with `-c` or `--config-dir`.
- **Static builds:** a folder with `iframe.html` and `index.json` is a build, so `tree` skips it.
- **Large files:** `read` gives empty text for a file above `MAX_BYTES`.
- **Speed:** `blocks` gives the outer block only, so a file with many open brackets stays linear.

### Add an audit rule

1. Add a `Rule` to `rules_upgrade.py` or `rules_quality.py`. The message says the fix.
2. Add a hit case and a near miss case to the table in the test file. A test compares the table with the rule list.
