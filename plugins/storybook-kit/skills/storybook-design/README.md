---
description: "The guide to the skill storybook-design: plan the stories before anyone writes them."
tags: [readme, storybook-kit]
timestamp: 2026-12-23T12:00:00Z
---

# storybook-design

Decide what a Storybook shows, and give a story plan that the owner can approve before anyone writes a story.

## What it does

A command lists each closed prop value of each component and the stories that prove it. The model adds the states that no prop shows, and chooses the content, the names, the order, the docs text, the modes and the widths. The result is a table with a reason for each story, and the gaps against the stories that exist.

## Commands

Run them from the plugin folder. They show an example project.

```bash
PYTHONPATH=src python3 -m devkit_storybook.facts --root tests/fixtures/react-states
PYTHONPATH=src python3 -m devkit_storybook.states --root tests/fixtures/react-states
```

## Code

| Module | Test |
|---|---|
| `src/devkit_storybook/facts.py` | `src/devkit_storybook/test_skill_example_storybook_design.py` |
| `src/devkit_storybook/states.py` | `src/devkit_storybook/test_skill_example_storybook_design.py` |

## Evals

- `storybook-design-trigger`
- `storybook-design-behaviour`
- `storybook-design-types`
- `storybook-design-no-trigger`

## References and examples

- [references/method.md](references/method.md): how to choose the states, the content, the screens, the order and the checks.
- [references/sidebar-and-docs.md](references/sidebar-and-docs.md): the facts about names, groups, order, docs pages, modes and widths.
- [examples/story-plan.md](examples/story-plan.md): the shape of the result.
- [examples/states.md](examples/states.md): an example run.
- [examples/facts.md](examples/facts.md): an example run.

## Limits

- Do not write facts about Storybook from memory. A model knows the versions before 11 best, and 11 removed many of their options.
- The skill writes no story and changes no file. After the approval, `storybook-stories` writes the stories, `storybook-config` sets the order, the themes and the widths, and `storybook-test` adds the checks.
- `states` reads text with patterns. It proves a value only from a literal arg or a literal default. `not proven` is not the same as missing.
- `states` reads props in React files with TypeScript, in Astro files and in Svelte files. It does not follow a type into a different file, and it does not read a `.stories.svelte` file.
- Do not change the design of the component. Write a doubt about it as an open question.
