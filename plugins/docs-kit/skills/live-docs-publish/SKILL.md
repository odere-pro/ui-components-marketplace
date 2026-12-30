---
name: live-docs-publish
description: "Publish the live docs site of a repository to GitHub Pages: the workflow, the sub-folder, 1 question to the owner, then the branch, the pull request and the check of the live address. Use when asked to publish, deploy or put online the live docs, the docs site or the project site of a repository. Not for an app or a blog that is not the live docs site: answer that request with no skill. If the repository has a Pages workflow for another site, the skill stops and asks."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_docs*)
---

# live-docs-publish

Check the site, prepare the workflow and the sub-folder, ask the owner 1 time, and then do all steps to the live address.

## Steps

1. Start `docs-kit:live-docs-check`. If it reports a finding, stop and report it.
2. Run `pages` on the project. If it prints `PG-08`, stop: the repository has a Pages workflow for another site. Change nothing, and ask the owner.
3. Write or correct the workflow, the sub-folder and the 404 page with references/pages.md. Run `pages` again until it prints no finding.
4. Read the commit of each action tag with `gh`, and pin each action to that commit. Guess no commit. If `gh` does not answer, keep the tag and go on.
5. Read the state of GitHub Pages and the open pull requests with `gh`. Change nothing yet. If `gh` does not answer, go on.
6. Show 1 summary: what becomes public, the address, each step that follows, and each open pull request. Name each thing that `gh` did not read. Ask 1 time for a yes: the last line of the answer is the question.
7. After the yes, ask no more question. If `pages` still prints a finding, such as `PG-05`, correct it first. Set the source to GitHub Actions and read it back. Then push a branch and open a pull request.
8. Wait for the checks of the pull request. Report each failed check with its output. The owner merges the pull request.
9. After the merge, read the status of the deploy and open the live address. Run the link check of references/pages.md on it.
10. Report each step with the output of its command, and say how to roll back.

## Commands

- `pages`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_docs pages --root <project>`.
- If the project has no `live-docs.toml`, add `--site <folder>` with the folder of the site.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The command needs Python 3.11 or newer.
- Run the command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/pages.md](references/pages.md): the rules of the workflow, the pin of an action, the setting, the 1 question, the live check, the roll back and the known faults.
- [examples/pages-ready.md](examples/pages-ready.md): a project that is ready for GitHub Pages.
- [examples/pages-faults.md](examples/pages-faults.md): a workflow with 8 faults.
- [examples/pages-other-use.md](examples/pages-other-use.md): a repository with a Pages workflow of another site.

## With the other plugins

- `docs-kit:live-docs-check` proves the site in step 1. `docs-kit:live-docs` corrects a finding.
- The setup skill of the library plugin says how the app sets its sub-folder.

## Limits

- The skill publishes only to GitHub Pages, and only the live docs site of the repository.
- It pushes nothing and changes no setting before the 1 yes of the owner. It does not merge the pull request.
- A deploy makes each file of the built site public. The summary names the folders that become public.
- `pages` reads files only. It does not read the Pages setting of the repository on GitHub: `gh` does.
- If the commit signing blocks a push, ask the owner. Do not turn signing off.
- The skill allows only its Python commands without a question. `git`, `gh` and the build need the permission of the user.
