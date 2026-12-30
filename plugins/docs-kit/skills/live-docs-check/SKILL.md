---
name: live-docs-check
description: "Check a live docs site against its spec file, the fixed shape and the facts of the project, and report each fault with its code, its page and its line. Use when asked to check, review or audit the live docs or a docs site, or when asked if the docs are still true. It reports and changes no file. To make or correct the site, use live-docs. For the look of 1 screen, use a design review skill. For a Storybook, use a Storybook skill."
allowed-tools: Read, Glob, Grep, Bash(PYTHONPATH=* python3 -m ui_docs*)
---

# live-docs-check

Run the checks of code on the spec file and the built site, report each finding with its code, and change no file.

## Steps

1. Find `live-docs.toml` in the project. If the project has none, say so: the shape checks then do not run.
2. Run `spec` on the file. Copy each finding and each `note` line.
3. Run `blocks` on the app. A `BL-01` line names a component that the installed version does not have.
4. Find the built site. If the permission allows a build, build it first. If not, say that the pages can be old.
5. Run `check` with `--spec`, `--data`, `--root` and `--base`. Leave out an option only when the project does not have its folder.
6. Report the findings, the worst first. Give each one its code, its page, its line and the rule of references/codes.md.
7. Name each line `not checked`. Name each check that only a browser can do: references/codes.md lists them.
8. Change no file. Offer `docs-kit:live-docs` to correct the findings that the owner picks.

## Commands

- `spec`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_docs spec --file <app>/live-docs.toml --root <project>`.
- `blocks`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_docs blocks --root <app>`.
- `check`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_docs check --site <dist> --spec <app>/live-docs.toml --data <folder> --root <project> --base <sub-folder>`.
- `--data` is the folder with `results.json`. `--base` is the sub-folder of the site. Leave it out when the site has none.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/codes.md](references/codes.md): each code of `spec`, `blocks` and `check`, how to rank the findings, and what only a browser proves.
- [examples/check.md](examples/check.md): the check of a site with 7 faults of facts.
- [examples/shape.md](examples/shape.md): the check of a site with 4 faults of shape.

## With the other plugins

- `docs-kit:live-docs` corrects the findings that the owner picks.
- The test skill of the library plugin does the looks in a browser: `astro-kit:astro-test`, `svelte-kit:svelte-test` or `react-kit:react-test`.
- For a review of the look of the pages, offer `design-principles:design-review`.

## Limits

- The skill changes no file. It reports, and the owner picks.
- `check` reads the built files and opens no page. It does not prove the look, the widths, the keys or the place of the foot.
- A line `not checked` is not a pass. With no `--spec`, none of the 14 shape checks runs.
- A finding of `spec` for the thread or the titles stops the shape checks. Correct the spec file first.
- The skill allows only its Python commands without a question. A build needs the permission of the user.
