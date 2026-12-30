---
description: "The guide to the skill live-docs."
tags: [readme, docs-kit]
timestamp: 2026-12-29T18:00:00Z
---

# live-docs

Write the spec file from the sources, and build the fixed thread on 1 page from the closed list of blocks. Code proves each fact and the shape.

## What it does

The `sources` command lists where the facts of a project are. The model writes the spec file `live-docs.toml`, and the `spec` command checks it against the fixed thread. The model then writes an export for each fact, the shell and the sections from the closed list of blocks. The `check` command compares the built pages with the spec, the data, the links and the commit. The skill asks no question before the build, and it gives 1 summary at the end.

## Commands

Run them from the plugin folder:

```bash
PYTHONPATH=src python3 -m ui_docs sources --root tests/fixtures/docs-orders
PYTHONPATH=src python3 -m ui_docs blocks --root tests/fixtures
PYTHONPATH=src python3 -m ui_docs spec --file tests/fixtures/docs-orders/web/live-docs.toml --root tests/fixtures/docs-orders
PYTHONPATH=src python3 -m ui_docs spec --file tests/fixtures/spec-faults/live-docs.toml --root tests/fixtures/docs-orders
```

## Code

| Module | Test |
|---|---|
| `src/ui_docs/cli.py` | `src/ui_docs/test_skill_examples.py` |
| `src/ui_docs/sources.py` | `src/ui_docs/test_docs_sources.py` |
| `src/ui_docs/blocks.py` | `src/ui_docs/test_blocks.py` |
| `src/ui_docs/spec.py`, `src/ui_docs/spec_file.py` | `src/ui_docs/test_spec.py` |

## Evals

- `live-docs-trigger`
- `live-docs-trigger-life-docs`
- `live-docs-trigger-explain`
- `live-docs-no-trigger`
- `live-docs-no-trigger-readme`
- `live-docs-one-shot`
- `live-docs-thread-library`
- `live-docs-blocks`
- `live-docs-svelte`
- `live-docs-react`
- `live-docs-behaviour`
- `live-docs-gap`
- `live-docs-old-version`

## References and examples

- [references/thread.md](references/thread.md): the fixed thread, what each part answers, and the sections for each kind of repository.
- [references/spec.md](references/spec.md): the keys of `live-docs.toml`, good and bad acceptance lines, and each code of `spec`.
- [references/blocks.md](references/blocks.md): the closed list of blocks, when to use another block, and how a block joins the page.
- [references/choose-a-block.md](references/choose-a-block.md): good and bad choices of a component, each one from an earlier session.
- [references/layout.md](references/layout.md): the numbers, the Frame, the foot of the left column, the search, the buttons, the widths and the verdicts of the owner.
- [references/framework-astro.md](references/framework-astro.md): the build, the sub-folder, the head scripts, Markdown, the code colours, the search and the document pages in Astro.
- [references/framework-svelte.md](references/framework-svelte.md): the same points for Svelte and SvelteKit, and what no build proves.
- [references/framework-react.md](references/framework-react.md): the same points for React, and what no build proves.
- [references/facts-from-code.md](references/facts-from-code.md): how to export each kind of fact.
- [references/content-rules.md](references/content-rules.md): the rules for the text, each with a good and a bad example.
- [references/build-limits.md](references/build-limits.md): the policy, the head scripts, the font, the sub-folder, the colours of the code, the size and the search index.
- [references/mistakes.md](references/mistakes.md): the typical mistakes, the 8 drifts and the gaps of the kit, each with its rule and the check that finds it.
- [examples/sources.md](examples/sources.md): the sources of a small project.
- [examples/blocks-run.md](examples/blocks-run.md): the list of blocks against the installed facts.
- [examples/spec-good.md](examples/spec-good.md): a right spec file and the output of `spec`.
- [examples/spec-bad.md](examples/spec-bad.md): a spec file with 12 faults and the output of `spec`.

## Limits

- The skill does not publish the site. The skill `live-docs-publish` does it.
- It writes no fact that no file has. It says on the page that the thing does not exist, and it names the gap in the summary.
- The facts of the installed version are the only source of a prop, a slot or an event. If the facts differ from a reference of this skill, follow the facts and report the difference.
- The skill allows only its Python commands without a question. The export, `npm`, `npx` and the build need the permission of the user.
- `check` reads the built files and opens no page. A browser proves the look, the widths, the keys and the place of the foot.
- For Svelte and React, the references name each point that no build proves. Report each such point that the site uses.
- Kit 1.0.0 has gaps that a site fills with local code. references/mistakes.md lists them, and the summary names each one that the site fills.
