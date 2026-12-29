---
name: react-setup
description: "Install the @odere-pro packages in a React app, import the theme 1 time, set the language and the dark or light mode, and prove 1 component on a page. Use when asked to add, install or set up the @odere-pro components in a new or existing React app, or to give an app its first mode switch."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_react.facts*)
---

# react-setup

Make a React app ready for the `@odere-pro` components, and prove it with 1 component on 1 page.

## Steps

1. Run the `facts` command on the app. It prints the installed versions, the path of the facts, the theme imports, the language and the mode.
2. If `@odere-pro/ui-components-kit-react` is not installed, ask the owner before you install it. Use the package manager of the lockfile, such as `npm install @odere-pro/ui-components-kit-react @odere-pro/ui-components-kit-css`.
3. Install each `@odere-pro` package that a file of the app imports. A strict package manager hides the packages that only a component needs.
4. Run `facts` again. If it still finds no package or no facts, stop and tell the owner. Do not guess a prop.
5. Read `index.md` at the path that `facts` prints. It names the layout components that import the theme for you.
6. If the app uses no such component, import `@odere-pro/ui-components-kit-css/theme.css` 1 time in the file that starts the app, such as `src/main.tsx`.
7. Set `lang` on the `html` element to the language of the texts. The element is in `index.html`, or in the component that draws the document on a server.
8. Pick 1 of the 3 kinds of mode with references/modes.md. If the user must switch the mode, read the facts file of the ModeSwitch and do each item under its heading "Needs". Then read its "Mistakes".
9. Put 1 component on 1 page. Copy the example from its facts file.
10. Give the content a margin: use a layout component of step 5. If the app has its own layout, set the `padding` of its `main` with a `--ui-space-` variable.
11. Run `facts` until it has 0 findings. Then run the type check, such as `tsc --noEmit`, and the build. The build alone does not find a wrong prop.
12. Open the page in the dark mode and in the light mode. Report what you saw, or say that you did not open it.

## Commands

- `facts`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_react.facts`.
- Add the path of the app when it is not the current folder, such as `--root apps/shop`.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/modes.md](references/modes.md): the 3 kinds of mode and what each one needs.
- [examples/facts-before.md](examples/facts-before.md): an app with 3 faults.
- [examples/facts-after.md](examples/facts-after.md): the same app after the setup.

## With the other plugins

- To set up a Storybook in the app, use `storybook-kit:storybook-config`.
- To choose the colours of a brand, use `design-principles:design-colour` first. Then `react-theme` writes them.

## Limits

- If the package manager does not find a package, stop and give the owner its message. Do not use a different package or source.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
- The line `mismatch` of `facts` tells if the React of the app is too old for the package. Upgrade React first, with its own guide.
- The command reads files. It cannot see a page that a server makes at run time.
