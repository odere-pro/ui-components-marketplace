---
description: "The guide to the skill react-test."
tags: [readme, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# react-test

Prove a page with the type check first, then with a browser test that uses it as a person does.

## What it does

The type check compares the props with the types of each component. A browser test then finds the parts by their role and name, uses the keyboard and checks both modes. The `facts` command finds a fault of the setup before a test hides it.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_react.facts --root tests/fixtures/shop-clean
```

## Code

| Module | Test |
|---|---|
| `src/ui_react/facts.py` | `src/ui_react/test_ui_facts.py`, `src/ui_react/test_skill_examples.py` |

## Evals

- `react-test-trigger`
- `react-test-behaviour`
- `react-test-no-trigger`

## References and examples

- [references/browser.md](references/browser.md): how to test a page in a browser.
- [examples/page-test.md](examples/page-test.md): a browser test of a page.
- [examples/facts.md](examples/facts.md): the setup before the tests.

## Limits

- The tests of the library cover the components. Test your page: its texts, its data and its joins.
- A test of the final state does not see a flash of the wrong mode. The `facts` command finds the missing script.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
