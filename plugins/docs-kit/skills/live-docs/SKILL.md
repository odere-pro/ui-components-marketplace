---
name: live-docs
description: "Make a live docs site for a repository in one shot with the @odere-pro components, in Astro, Svelte or React. The site is 1 scroll page: a landing area, then the parts Idea and results, How it works, Architecture, Documentation and FAQ. Each fact comes from the code. Use when asked for live docs, life docs, a docs site, a project site, a page that explains this repository, or docs that stay in step with the code, or to add or change 1 part of such a site. To check a site and change no file, use live-docs-check. To put the site online, use live-docs-publish. For 1 screen of an app, use the compose skill of the library plugin. For the docs pages of a Storybook, use a Storybook skill."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_docs*)
---

# live-docs

Write the spec file from the sources, and build the fixed thread on 1 page from the closed list of blocks. Code proves each fact and the shape.

## Steps

Ask no question before the build. Decide with the rules of the references, and put each open point in the 1 summary of step 14.

To make a site, do all steps. To add or change 1 part, change the spec file first, and then do the steps 6 to 14 for that part.

1. Run `sources` on the project. It lists each source of facts, each app with its library, and the repository.
2. Pick the framework. An app that exists wins. If the request names a framework, use it. If not, use Astro in the folder `site/`. Then read the reference of that framework: references/framework-astro.md, references/framework-svelte.md or references/framework-react.md.
3. If no app exists, start the setup skill of the library plugin: `astro-kit:astro-setup`, `svelte-kit:svelte-setup` or `react-kit:react-setup`.
4. Run `blocks` on the app. If it prints `BL-01` or `BL-02`, stop and say why. Offer the upgrade skill or the setup skill of the library plugin.
5. Write `live-docs.toml` in the site folder with references/thread.md, references/spec.md and references/blocks.md. If the file exists, change only what the request names.
6. Run `spec`. Correct each finding. Keep each `note` line for the summary.
7. Write the export for each fact with references/facts-from-code.md. Run it 2 times: the 2 results must be equal.
8. Start `design-principles:design-screen` for the landing area. Read the facts file of each component of the shell. Then write the shell with references/layout.md and the reference of the framework.
9. Write each section with the components of its block. Read the facts file of each component first, and read references/choose-a-block.md.
10. Write the text with references/content-rules.md. Keep each sentence that has no source for the summary.
11. Build the site with references/build-limits.md.
12. Run `check` with `--spec`, `--data`, `--root` and `--base`. Correct each finding. A line `not checked` is not a pass.
13. Start the audit skill of the library plugin, and run the type check and the browser tests of its test skill. Look at each width of references/layout.md in both modes.
14. Compare the site with each row of references/mistakes.md. Then give 1 summary.

The summary of step 14 has these parts:

- Each part of the site, and the file that each fact comes from.
- Each thing that the project does not have, and each gap of the kit that local code fills.
- Each gap of references/mistakes.md that the site does not fill, with its effect on the reader.
- Each check that did not run, and each look that you did not do.
- Each `note` line of `spec`. If the spec has only the repository link, ask here for the links of the owner.

If the request names a publish, start `docs-kit:live-docs-publish` after the summary.

## Commands

- `sources`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_docs sources --root <project>`.
- `blocks`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_docs blocks --root <app>`.
- `spec`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_docs spec --file <app>/live-docs.toml --root <project>`.
- `check`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_docs check --site <dist> --spec <app>/live-docs.toml --data <folder> --root <project> --base <sub-folder>`.
- `--data` is the folder with `results.json`. `--base` is the sub-folder of the site. Leave it out when the site has none.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/thread.md](references/thread.md): the fixed thread, what each part answers, and the sections for each kind of repository.
- [references/spec.md](references/spec.md): the keys of `live-docs.toml`, good and bad acceptance lines, and each code of `spec`.
- [references/blocks.md](references/blocks.md): the closed list of blocks, when to use another block, and how a block joins the page.
- [references/choose-a-block.md](references/choose-a-block.md): good and bad choices of a component, each one from an earlier session.
- [references/layout.md](references/layout.md): the numbers, the Frame, the left column at a wide and at a narrow width, its foot, the search, the buttons, the items, the widths and the verdicts of the owner.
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

## With the other plugins

- `design-principles:design-screen` plans the landing area of step 8. After the build, offer `design-principles:design-review`.
- The library plugin of the app gives the setup, the audit and the tests: `astro-kit`, `svelte-kit` or `react-kit`.
- The audit skill is `astro-kit:astro-check`, `svelte-kit:svelte-review` or `react-kit:react-review`.
- If the plugin of the library is not installed, say so in the summary, and do the step with the facts of the package.
- For the docs pages of a Storybook, use `storybook-kit:storybook-config`.

## Limits

- The skill does not publish the site. The skill `live-docs-publish` does it.
- It writes no fact that no file has. It says on the page that the thing does not exist, and it names the gap in the summary.
- The facts of the installed version are the only source of a prop, a slot or an event. If the facts differ from a reference of this skill, follow the facts and report the difference.
- The skill allows only its Python commands without a question. The export, `npm`, `npx` and the build need the permission of the user.
- `check` reads the built files and opens no page. A browser proves the look, the widths, the keys and the place of the foot.
- For Svelte and React, the references name each point that no build proves. Report each such point that the site uses.
- Kit 1.0.0 has gaps that a site fills with local code. references/mistakes.md lists them, and the summary names each one that the site fills.
