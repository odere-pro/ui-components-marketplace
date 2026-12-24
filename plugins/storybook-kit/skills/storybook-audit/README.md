---
description: "The guide to the skill storybook-audit: review a Storybook and rank the findings."
tags: [readme, storybook-kit]
timestamp: 2026-12-22T12:00:00Z
---

# storybook-audit

Give a ranked list of findings with evidence. Code finds the mechanical part, and the model judges the rest.

## What it does

A command scans the stories, the configuration and the scripts, and prints ranked findings and the open items of the Guide page. The model then reads a sample of the stories and judges what code cannot see.

## Commands

Run them from the plugin folder. They show an example project.

```bash
PYTHONPATH=src python3 -m devkit_storybook.facts --root tests/fixtures/react-faults
PYTHONPATH=src python3 -m devkit_storybook.audit --root tests/fixtures/react-faults
PYTHONPATH=src python3 -m devkit_storybook.states --root tests/fixtures/react-faults
```

## Code

| Module | Test |
|---|---|
| `src/devkit_storybook/facts.py` | `src/devkit_storybook/test_skill_example_storybook_audit.py` |
| `src/devkit_storybook/audit.py` | `src/devkit_storybook/test_skill_example_storybook_audit.py` |
| `src/devkit_storybook/states.py` | `src/devkit_storybook/test_storybook_states.py` |

## Evals

- `storybook-audit-trigger`
- `storybook-audit-behaviour`
- `storybook-audit-no-trigger`

## References and examples

- [references/checklist.md](references/checklist.md): what the model judges.
- [examples/facts.md](examples/facts.md): an example run.
- [examples/audit.md](examples/audit.md): an example run.

## Limits

- Do not write facts about Storybook from memory. A model knows the versions before 11 best, and 11 removed many of their options.
- If a hook or a permission rule denies `npx`, do not look for a way around it. Do what its message says, and name each check that did not run.
- A finding against a written project rule is not a finding. Name it as a question.
- The commands read text with patterns. They do not run the stories.
