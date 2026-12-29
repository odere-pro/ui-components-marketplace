---
name: astro-docs
description: "Make or check a live docs site for a project with Astro and the @odere-pro components: 1 page or many that show the commands, the API, the results, the diagrams and the documents of the project, with each fact from the code. Use when asked for a docs site, a project site, a documentation page on GitHub Pages, or docs that stay in step with the code, or to check such a site. For 1 document page or 1 screen, use astro-compose. For the docs pages of a Storybook, use a Storybook skill."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_astro.docs*), Bash(PYTHONPATH=* python3 -m ui_astro.facts*), Bash(PYTHONPATH=* python3 -m ui_astro.audit*)
---

# astro-docs

Take each fact of the site from the code of the project, and show it 1 time. A check then finds each fact that is not true.

## Steps

To make a site, do all steps. To add 1 part, do the steps 1 to 3 and 5 to 15 for that part. To check a site, do the steps 1 and 2, and then 12 to 15.

1. Run `facts` on the Astro app. If it finds no package or no facts, stop and tell the owner. Offer the skill `astro-setup`.
2. Read `index.md` at the path that `facts` prints. If it does not name the PageFoot, the version is too old: stop, say why, and offer `astro-upgrade`. If it names a pattern for live docs, read that pattern. If not, read the document page pattern and references/site-parts.md.
3. Run `docs sources` on the project. It lists each source of facts with its count. For a kind with `none found`, search the code before you say that the project does not have it.
4. Ask the owner about the readers, the parts and the host. Ask all questions in 1 message. If the request answers them, do not ask.
5. Write the plan: each part, its facts, and the file that each fact comes from. Start `design-principles:design-screen` for the home page. Show the plan and wait for a yes, if the request did not give it.
6. Write the export for each fact with references/facts-from-code.md. Give each data file a strict schema.
7. Run the export 2 times. The 2 results must be equal. If you have no permission to run it, say so in the report.
8. Write 1 layout with the search, the mode, the lists and the page foot. The home page and each document page use it. Read the facts file of each part first.
9. Write each part. It reads its numbers, commands and lists from the data files. Use `astro-build` for a part with no pattern.
10. Write the text of each part with references/content-rules.md. Mark each sentence that has no source, and ask the owner.
11. Make the search index from the same data as the pages. Set the build with references/build-limits.md.
12. Run `docs check` on the built site with `--data`, `--root` and `--base`. Correct each finding. A line `not checked` is not a pass.
13. Run `audit`, the type check and the browser tests of `astro-test`. The table of the checks in references/site-parts.md says what a browser must prove.
14. Look at each part at 1440 px and 375 px in both modes.
15. Report the source of each fact, the gaps of the project and each check that did not run.

When you check a site, report the findings, the worst first, each with its page. Change no file before the owner picks.

## Commands

- `docs sources`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_astro.docs sources --root <project>`.
- `docs check`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_astro.docs check --site <dist> --data <folder> --root <project> --base <sub-folder>`.
- `facts`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_astro.facts --root <app>`.
- `audit`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_astro.audit --root <app>`.
- `--data` is the folder with `results.json`. `--base` is the `base` of the Astro config. Leave it out when the config has none.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/site-parts.md](references/site-parts.md): the parts of the site with their components, the widths, the keys, and each check with who runs it.
- [references/facts-from-code.md](references/facts-from-code.md): how to export each kind of fact.
- [references/content-rules.md](references/content-rules.md): the rules for the text, each with a good and a bad example.
- [references/build-limits.md](references/build-limits.md): the policy, the sub-folder, the colours of the code, the size and the search index.
- [examples/sources.md](examples/sources.md): the sources of a small project.
- [examples/check.md](examples/check.md): the check of a site with faults.

## With the other plugins

- `design-principles:design-screen` plans the home page of step 5.
- After the build, offer a review of the pages with `design-principles:design-review`.
- For the docs pages of a Storybook, use `storybook-kit:storybook-config`.

## Limits

- The skill does not publish the site. The owner does it.
- It writes no fact that no file has. It asks the owner, or it says on the page that the thing does not exist.
- The facts of the installed version are the only source of a prop, a slot or an event. If the facts differ from a reference of this skill, follow the facts and report the difference.
- The skill allows only its Python commands without a question. The export, `npm`, `npx` and the build need the permission of the user.
- `docs check` reads the built files. It opens no page, so it proves 8 of the 40 checks.
