---
description: "The guide to the skill svelte-test."
tags: [readme, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# svelte-test

Prove a page with the type check first, then with a browser test that uses it as a person does.

## What it does

The type check compares the props with the types of each component. A browser test then finds the parts by their role and name, uses the keyboard and checks both modes. The `facts` command finds a fault of the setup before a test hides it.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_svelte.facts --root tests/fixtures/shop-clean
```

## Code

| Module | Test |
|---|---|
| `src/ui_svelte/facts.py` | `src/ui_svelte/test_ui_facts.py`, `src/ui_svelte/test_skill_examples.py` |

## Evals

- `svelte-test-trigger`
- `svelte-test-behaviour`
- `svelte-test-no-trigger`

## References and examples

- [references/browser.md](references/browser.md): how to test a page in a browser.
- [examples/page-test.md](examples/page-test.md): a browser test of a page.
- [examples/facts.md](examples/facts.md): the setup before the tests.

## Limits

- The tests of the library cover the components. Test your page: its texts, its data and its joins.
- A test of the final state does not see a flash of the wrong mode. The `facts` command finds the missing script.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
