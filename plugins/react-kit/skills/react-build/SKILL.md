---
name: react-build
description: "Pick the @odere-pro/ui-components-kit-react component for 1 need on a page and write it with its real props, content and events, with the empty, error, loading and long-text states. Use when asked to add or change 1 part of a page in a React app that uses @odere-pro, such as a button, a form, a select, a file upload, a menu, a table or a dialog, or when asked which @odere-pro component or prop to use. For a whole screen, use react-compose."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_react.facts*), Bash(PYTHONPATH=* python3 -m ui_react.audit*)
---

# react-build

Pick the component that fits the need, write it with the props of the installed version, and give each state.

## Steps

1. Run the `facts` command on the app. It prints the installed versions, the path of the facts, the theme imports, the language and the mode.
2. If it finds no package or no facts, stop and tell the owner. Offer the skill `react-setup`. Do not guess a prop.
3. Read `index.md` at the path that `facts` prints. Find the need in the tables under "Choose by need", and compare the rows near it. If the index has no such tables, pick by the line "What it is for".
4. If the need names a place for other parts, pick the component that makes that place. Such a place is the columns of a screen, or a panel next to a control. Then pick the parts in it.
5. Read the file of that component. If its heading "Use something else when" names a better one, read that file instead.
6. If no component fits, say so. Write plain HTML with the `--ui-` variables of `theme.md`.
7. Do each item under the heading "Needs". Copy each prop name and each value from the table "Props".
8. Write the content, the events and the values of a form with references/syntax.md. React drops a wrong one, and the page shows no error.
9. Give the part its states with references/states.md: no data, an error, a wait and a long text.
10. Give each text in the language of the page. A component holds no text of its own.
11. Read the heading "Mistakes" and compare each line with your code.
12. Run `audit` with `--file` for each file that you changed. Correct each finding.
13. Run the type check, such as `tsc --noEmit`. It finds a wrong prop and a wrong event. Then run the build, which finds neither.

## Commands

- `facts`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_react.facts`.
- `audit`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_react.audit`. Add `--file <path>` for 1 page.
- Add the path of the app when it is not the current folder, such as `--root apps/shop`.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/syntax.md](references/syntax.md): content, events, form values, classes and texts with braces.
- [references/states.md](references/states.md): the states of a part and how to show each one.
- [examples/audit.md](examples/audit.md): the check of 1 page.
- [examples/states.md](examples/states.md): a table with its empty state and its error.

## With the other plugins

- If you made a new component and the project has a Storybook, write its stories with `storybook-kit:storybook-stories`.
- If the owner asks what the page must hold, plan it with `design-principles:design-screen` before the code.

## Limits

- The facts of the installed version are the only source of a prop, a place for content or an event. If a file does not name it, it does not exist.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The `audit` command reads the markup of 1 file at a time. It does not follow a value through a variable.
