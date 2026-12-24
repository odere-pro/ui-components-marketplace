---
description: "The guide to the skill storybook-debug: find the cause of a Storybook fault."
tags: [readme, storybook-kit]
timestamp: 2026-12-22T12:00:00Z
---

# storybook-debug

Start from the symptom, find the layer that broke, prove the cause, and only then change a file.

## What it does

The model reproduces the symptom with the smallest command, finds the layer that broke and proves the cause before the fix. The references hold a symptom table and the error codes.

## Commands

Run them from the plugin folder. They show an example project.

```bash
PYTHONPATH=src python3 -m devkit_storybook.facts --root tests/fixtures/react-faults
PYTHONPATH=src python3 -m devkit_storybook.audit --root tests/fixtures/react-faults
```

## Code

| Module | Test |
|---|---|
| `src/devkit_storybook/facts.py` | `src/devkit_storybook/test_skill_example_storybook_debug.py` |
| `src/devkit_storybook/audit.py` | `src/devkit_storybook/test_storybook_audit.py`, `src/devkit_storybook/test_storybook_quality.py` |

## Evals

- `storybook-debug-trigger`
- `storybook-debug-behaviour`
- `storybook-debug-no-tests`
- `storybook-debug-no-trigger`

## References and examples

- [references/symptoms.md](references/symptoms.md): the symptom table.
- [references/error-codes.md](references/error-codes.md): the `SB_` error codes.
- [examples/facts.md](examples/facts.md): an example run.

## Limits

- Do not write facts about Storybook from memory. A model knows the versions before 11 best, and 11 removed many of their options.
- If a hook or a permission rule denies `npx`, do not look for a way around it. Do what its message says, and name each check that did not run.
- `storybook doctor` checks packages. It says that all is good when a story or the preview file is broken.
- If you cannot run the project, say which cause is likely and which check proves it. Do not call it proved.
