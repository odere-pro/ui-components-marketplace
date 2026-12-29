---
name: react-compose
description: "Build a whole screen of a React app from the @odere-pro patterns and join its parts with state and events. Use when asked for an app screen, a dashboard, a chat with an agent, an agent task view, a document page or a table with a filter in an app that uses @odere-pro, or to make the parts of a screen work together. For 1 part, use react-build."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_react.facts*), Bash(PYTHONPATH=* python3 -m ui_react.audit*)
---

# react-compose

Build the screen from the pattern of the installed version, then join its parts with state and events.

## Steps

1. Run the `facts` command on the app. It prints the installed versions, the path of the facts, the theme imports, the language and the mode.
2. If it finds no package or no facts, stop and tell the owner. Offer the skill `react-setup`. Do not guess a prop.
3. Start the skill `design-principles:design-screen` and get its plan, before you open `index.md` or write code. A short plan of your own does not replace it. If the user gave a plan, use that one.
4. Read `index.md` at the path that `facts` prints. Pick the pattern by the work of the user, and read its file.
5. If no pattern fits, say so. Then pick the layout component that fits: the screen of an app or a page to read.
6. Read the facts file of each part that the pattern names. If its heading "Needs" asks for more than the example of the pattern shows, do what "Needs" says. If the plan needs more than the facts give, follow references/gaps.md.
7. Put the layout and the navigation in 1 component around all pages, such as `App.tsx`. Give each page its own file, its `<title>` and its data. With few pages, the navigation can go at the top, if the facts of the layout allow it. Put each script that a heading "Needs" wants in the `head` of the document: the file that the server renders, or `index.html`.
8. Write the page with fixed data first. Show the empty state and the error state in the place of the data.
9. List the events of the parts from their tables "Events". For each one, write what the page does.
10. Join the events with references/events.md. An event changes the state of `useState`, and the props of the parts follow it.
11. If 1 component shows 1 record and then another one, do references/page-changes.md. React keeps its state.
12. Give the `seal` to 1 button: the main action. Count the layout and the page together.
13. Run `audit` on the app and correct each finding. Then run the type check and the build.
14. Open the page at 390 px. `scrollWidth` of the document must not be more than `clientWidth`. Each column of the main task must be in view (references/gaps.md). Open a document page at 320 px, 1200 px and 1280 px too: the outline shows 1 time.
15. Do the whole task on the page with the keyboard only and in both modes. Say which check of steps 14 and 15 you did not do.
16. Report who made the plan of step 3, the components of the page by name, the main action, the states and the gaps. Then list the checks that did not run.

## Commands

- `facts`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_react.facts`.
- `audit`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_react.audit`. Add `--file <path>` for 1 page.
- Add the path of the app when it is not the current folder, such as `--root apps/shop`.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/events.md](references/events.md): how to join the parts with state and events.
- [references/page-changes.md](references/page-changes.md): what React keeps when the page or the record changes.
- [references/gaps.md](references/gaps.md): what to do when the facts do not cover the need, the widths of a grid, and the columns of a table on a phone.
- [examples/screen.md](examples/screen.md): a screen with a filter, a question and an undo.
- [examples/audit.md](examples/audit.md): the check of the app of that screen.

## With the other plugins

- `design-principles:design-screen` makes the plan of step 3. This skill picks the parts and writes the code.
- After the build, offer a review of the screen with `design-principles:design-review`.
- If the project has a Storybook, write the stories of each new component with `storybook-kit:storybook-stories`.

## Limits

- The facts of the installed version are the only source of a prop, a place for content or an event. If a file does not name it, it does not exist.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The command `audit` counts the `seal` of a view together with its parts. A part that it cannot find, or a route that a router picks, is your work.
