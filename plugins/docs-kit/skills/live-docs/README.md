---
description: "The guide to the skill live-docs."
tags: [readme, docs-kit]
timestamp: 2026-12-29T18:00:00Z
---

# live-docs

Take each fact of the site from the code of the project, and show it 1 time. A check then finds each fact that is not true.

## What it does

The `sources` command lists where the facts of a project are. The model writes an export for each fact, the pages that read the data, and the text. The `check` command then compares the built pages with the data, the links and the commit. The skill can also add 1 part to a site, or check a site and change no file.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_docs sources --root tests/fixtures/docs-orders
PYTHONPATH=src python3 -m ui_docs check --site tests/fixtures/docs-faults/web/dist --data tests/fixtures/docs-faults/web/src/data --base /store-orders
```

## Code

| Module | Test |
|---|---|
| `src/ui_docs/cli.py` | `src/ui_docs/test_docs_sources.py`, `src/ui_docs/test_docs_check.py`, `src/ui_docs/test_skill_examples.py` |

## Evals

- `live-docs-trigger`
- `live-docs-behaviour`
- `live-docs-gap`
- `live-docs-check-faults`
- `live-docs-old-version`
- `live-docs-no-trigger`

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
- `check` reads the built files. It opens no page, so it proves 8 of the 40 checks.
