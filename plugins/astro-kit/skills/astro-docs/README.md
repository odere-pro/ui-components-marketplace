---
description: "The guide to the skill astro-docs."
tags: [readme, astro-kit]
timestamp: 2026-12-29T18:00:00Z
---

# astro-docs

Take each fact of the site from the code of the project, and show it 1 time. A check then finds each fact that is not true.

## What it does

The `docs sources` command lists where the facts of a project are. The model writes an export for each fact, the pages that read the data, and the text. The `docs check` command then compares the built pages with the data, the links and the commit. The skill can also add 1 part to a site, or check a site and change no file.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_astro.docs sources --root tests/fixtures/docs-orders
PYTHONPATH=src python3 -m ui_astro.docs check --site tests/fixtures/docs-faults/web/dist --data tests/fixtures/docs-faults/web/src/data --base /store-orders
PYTHONPATH=src python3 -m ui_astro.facts --root tests/fixtures/docs-orders/web
PYTHONPATH=src python3 -m ui_astro.audit --root tests/fixtures/docs-orders/web
```

## Code

| Module | Test |
|---|---|
| `src/ui_astro/docs.py` | `src/ui_astro/test_ui_docs_sources.py`, `src/ui_astro/test_ui_docs_check.py`, `src/ui_astro/test_skill_examples.py` |
| `src/ui_astro/facts.py` | `src/ui_astro/test_ui_facts.py`, `src/ui_astro/test_skill_examples.py` |
| `src/ui_astro/audit.py` | `src/ui_astro/test_ui_audit.py`, `src/ui_astro/test_skill_examples.py` |

## Evals

- `astro-docs-trigger`
- `astro-docs-behaviour`
- `astro-docs-gap`
- `astro-docs-check`
- `astro-docs-old-version`
- `astro-docs-no-trigger`
- `astro-compose-docs-no-trigger`

## References and examples

- [references/site-parts.md](references/site-parts.md): the parts of the site with their components, the widths, the keys, and each check with who runs it.
- [references/facts-from-code.md](references/facts-from-code.md): how to export each kind of fact.
- [references/content-rules.md](references/content-rules.md): the rules for the text, each with a good and a bad example.
- [references/build-limits.md](references/build-limits.md): the policy, the sub-folder, the colours of the code, the size and the search index.
- [examples/sources.md](examples/sources.md): the sources of a small project.
- [examples/check.md](examples/check.md): the check of a site with faults.

## Limits

- The skill does not publish the site. The owner does it.
- It writes no fact that no file has. It asks the owner, or it says on the page that the thing does not exist.
- The facts of the installed version are the only source of a prop, a slot or an event. If the facts differ from a reference of this skill, follow the facts and report the difference.
- The skill allows only its Python commands without a question. The export, `npm`, `npx` and the build need the permission of the user.
- `docs check` reads the built files. It opens no page, so it proves 8 of the 40 checks.
