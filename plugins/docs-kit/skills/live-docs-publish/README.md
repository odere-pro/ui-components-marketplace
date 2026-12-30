---
description: "The guide to the skill live-docs-publish."
tags: [readme, docs-kit]
timestamp: 2026-12-30T04:10:00Z
---

# live-docs-publish

Check the site, prepare the workflow and the sub-folder, ask the owner 1 time, and then do all steps to the live address.

## What it does

The skill `live-docs-check` proves the site first. The `pages` command checks the workflow, the sub-folder and the 404 page of the project. The model writes or corrects the workflow, reads the state of GitHub Pages, and shows 1 summary with 1 question. After the yes it does all steps, and it reports each one with the output of its command.

## Commands

Run it in a project that has a `.git/config` and a `live-docs.toml`:

```bash
PYTHONPATH=<plugin>/src python3 -m ui_docs pages --root .
```

## Code

| Module | Test |
|---|---|
| `src/ui_docs/cli.py` | `src/ui_docs/test_skill_examples.py` |
| `src/ui_docs/pages.py`, `src/ui_docs/pages_flow.py` | `src/ui_docs/test_pages.py` |
| `src/ui_docs/workflow.py` | `src/ui_docs/test_workflow.py` |

## Evals

- `live-docs-publish-trigger`
- `live-docs-publish-no-trigger`
- `live-docs-publish-ready`
- `live-docs-publish-other-use`

## References and examples

- [references/pages.md](references/pages.md): the rules of the workflow, the pin of an action, the setting, the 1 question, the live check, the roll back and the known faults.
- [examples/pages-ready.md](examples/pages-ready.md): a project that is ready for GitHub Pages.
- [examples/pages-faults.md](examples/pages-faults.md): a workflow with 8 faults.
- [examples/pages-other-use.md](examples/pages-other-use.md): a repository with a Pages workflow of another site.

## Limits

- The skill publishes only to GitHub Pages, and only the live docs site of the repository.
- It pushes nothing and changes no setting before the 1 yes of the owner. It does not merge the pull request.
- A deploy makes each file of the built site public. The summary names the folders that become public.
- `pages` reads files only. It does not read the Pages setting of the repository on GitHub: `gh` does.
- If the commit signing blocks a push, ask the owner. Do not turn signing off.
- The skill allows only its Python commands without a question. `git`, `gh` and the build need the permission of the user.
