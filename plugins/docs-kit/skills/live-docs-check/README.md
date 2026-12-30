---
description: "The guide to the skill live-docs-check."
tags: [readme, docs-kit]
timestamp: 2026-12-30T04:10:00Z
---

# live-docs-check

Run the checks of code on the spec file and the built site, report each finding with its code, and change no file.

## What it does

The `spec` command checks the file `live-docs.toml` against the fixed thread. The `blocks` command compares the closed list of blocks with the installed facts. The `check` command compares the built pages with the spec, the data, the links and the commit. The model copies each finding, ranks the findings, and names each check that did not run.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_docs check --site tests/fixtures/docs-faults/web/dist --spec tests/fixtures/docs-faults/web/live-docs.toml --data tests/fixtures/docs-faults/web/src/data --base /store-orders
PYTHONPATH=src python3 -m ui_docs check --site tests/fixtures/docs-shape-faults/web/dist --spec tests/fixtures/docs-shape-faults/web/live-docs.toml --base /store-orders
```

## Code

| Module | Test |
|---|---|
| `src/ui_docs/cli.py` | `src/ui_docs/test_docs_check.py`, `src/ui_docs/test_skill_examples.py` |
| `src/ui_docs/rules.py`, `src/ui_docs/links.py`, `src/ui_docs/project.py` | `src/ui_docs/test_docs_check.py`, `src/ui_docs/test_docs_parts.py` |
| `src/ui_docs/shape.py`, `src/ui_docs/shape_rules.py`, `src/ui_docs/shape_foot.py`, `src/ui_docs/shape_css.py` | `src/ui_docs/test_shape.py` |

## Evals

- `live-docs-check-trigger`
- `live-docs-check-no-trigger`
- `live-docs-check-faults`
- `live-docs-check-shape`

## References and examples

- [references/codes.md](references/codes.md): each code of `spec`, `blocks` and `check`, how to rank the findings, and what only a browser proves.
- [examples/check.md](examples/check.md): the check of a site with 7 faults of facts.
- [examples/shape.md](examples/shape.md): the check of a site with 4 faults of shape.

## Limits

- The skill changes no file. It reports, and the owner picks.
- `check` reads the built files and opens no page. It does not prove the look, the widths, the keys or the place of the foot.
- A line `not checked` is not a pass. With no `--spec`, none of the 14 shape checks runs.
- A finding of `spec` for the thread or the titles stops the shape checks. Correct the spec file first.
- The skill allows only its Python commands without a question. A build needs the permission of the user.
