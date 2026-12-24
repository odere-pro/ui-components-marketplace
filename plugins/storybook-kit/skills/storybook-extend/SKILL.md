---
name: storybook-extend
description: "Extend or customise a Storybook for a project need: decorators, toolbar switches, panels, local addons, presets, custom indexers, a published addon, or a framework or renderer package. Use when asked to write a Storybook addon, to add a panel, a toolbar button or a global switch, to wrap all stories, or to support a UI framework that Storybook does not support."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m devkit_storybook.facts*)
---

# storybook-extend

Use the smallest tool that solves the need, and keep it in the project until a second project needs it.

## Steps

1. Run the `facts` command on the project root. It prints the installed version, the framework, the built-in skills, the framework reference and the project rules.
2. Read each file that `project rules` names. A project rule wins over this skill and over the built-in skills.
3. If `record` says that the installed version is newer, read the live docs page that it names before you use a reference.
4. Write the need in one sentence. Pick the first tool in this list that solves it: parameter, arg, decorator, `globalTypes` toolbar, `.storybook/manager` file, local preset, published addon, framework package.
5. Look for an addon that exists. Check that it supports the installed major with `npm view <package> peerDependencies`.
6. Read references/extend.md for the tools inside a project. Read references/packages.md for a published addon, a framework or a renderer.
7. Write it. Import from `storybook/manager-api` and `storybook/preview-api`. Use an import from `storybook/internal` only when no public one exists, and list it in your report.
8. Add one story that shows the extension, and one test for its logic.
9. If a test searches for a text that `Intl` formats, change its spaces first: `text.replace(/\s+/g, ' ')`. `getByText` does this to the page, not to your text.
10. Run the new story and the new test. If you cannot run them, write "not proven" for each one in the report, with its command.
11. Prove it in dev and in the static build. Report the exit codes.

## Commands

- Run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m devkit_storybook.facts`.
- Add the path of the project when it is not the current folder, such as `--root packages/ui`.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/extend.md](references/extend.md): the tools inside a project.
- [references/packages.md](references/packages.md): an addon as a package, and frameworks.
- [examples/facts.md](examples/facts.md): an example run.

## Limits

- Do not write facts about Storybook from memory. A model knows the versions before 11 best, and 11 removed many of their options.
- The skill allows only its Python commands without a question. `npx`, `npm` and the build need the permission of the user.
- If a hook or a permission rule denies `npx`, do not look for a way around it. Do what its message says, and name each check that did not run.
- An import from `storybook/internal` can change in each version. Keep it in one file.
- Do not make a package for a need of one project.
