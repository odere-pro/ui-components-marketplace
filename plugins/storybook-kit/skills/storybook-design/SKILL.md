---
name: storybook-design
description: "Plan what a Storybook shows before anyone writes a story: which states of a component get a story, the texts and data in them, the names and the order in the sidebar, the docs page, the modes and widths, and when a whole screen or a flow gets a story. Use when asked to plan, design, choose or organise the stories of a component or a library, which stories a component needs, which prop values have no story yet, how to group the sidebar, or what each story must show. The result is a story plan, not code. Not to write the stories, not to rank the faults of a Storybook, and not to design an interface."
allowed-tools: Read, Glob, Grep, Bash(PYTHONPATH=* python3 -m devkit_storybook.facts*), Bash(PYTHONPATH=* python3 -m devkit_storybook.states*)
---

# storybook-design

Decide what a Storybook shows, and give a story plan that the owner can approve before anyone writes a story.

## Steps

1. Run the `facts` command on the project root. It prints the installed version, the framework, the built-in skills, the framework reference and the project rules.
2. Read each file that `project rules` names. A project rule wins over this skill and over the built-in skills.
3. If `record` says that the installed version is newer, read the live docs page that it names before you use a fact of references/sidebar-and-docs.md.
4. Run the `states` command on the package. Keep each line that ends with `none` or `not proven`. If a line says `not read`, open that type or that story and read it yourself.
5. List the states of each component with references/method.md. Then read its code for the states that no prop shows: an empty list, a long text, an error or a focus.
6. Give each state one story, or one reason to leave it out. Do not plan a story with 2 states, and do not plan each combination of the props.
7. Write the content of each story: the exact texts and data. Take them from the product. If you invent one, mark it as a proposal.
8. Decide which screens and flows get a story, which modes and widths each story needs, and what a reviewer must see in 1 look.
9. Read references/sidebar-and-docs.md. Then decide the title, the names, the order in the sidebar and the text of the docs page. Take the name of each setting from that file.
10. Give the plan in the shape of examples/story-plan.md. Each row of the table has the component, the story, the state, the content, the check and the reason. After the table come the gaps against the stories that exist, and the open questions. Then stop and let the owner approve it.

## Commands

- Run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m devkit_storybook.facts`.
- Run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m devkit_storybook.states`.
- Add the path of the project when it is not the current folder, such as `--root packages/ui`.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/method.md](references/method.md): how to choose the states, the content, the screens, the order and the checks.
- [references/sidebar-and-docs.md](references/sidebar-and-docs.md): the facts about names, groups, order, docs pages, modes and widths.
- [examples/story-plan.md](examples/story-plan.md): the shape of the result.
- [examples/states.md](examples/states.md): an example run.
- [examples/facts.md](examples/facts.md): an example run.

## Limits

- Do not write facts about Storybook from memory. A model knows the versions before 11 best, and 11 removed many of their options.
- The skill writes no story and changes no file. After the approval, `storybook-stories` writes the stories, `storybook-config` sets the order, the themes and the widths, and `storybook-test` adds the checks.
- `states` reads text with patterns. It proves a value only from a literal arg or a literal default. `not proven` is not the same as missing.
- `states` reads props in React files with TypeScript, in Astro files and in Svelte files. It follows a type and shared args into other files and installed packages. It does not read a `.stories.svelte` file.
- Do not change the design of the component. Write a doubt about it as an open question.
