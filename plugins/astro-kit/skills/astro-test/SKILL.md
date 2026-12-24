---
name: astro-test
description: "Test a page of an Astro app that uses the @odere-pro components: the type check and the build, a browser test, the keyboard, the accessibility rules, 2 narrow widths and both modes. Use when asked to write, add or run tests for such a page, or to test its forms, dialogs or mode switch. For the story tests of a Storybook, use a Storybook skill."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_astro.facts*)
---

# astro-test

Prove a page with the build first, then with a browser test that uses it as a person does.

## Steps

1. Run the `facts` command on the app. It prints the installed versions, the path of the facts, the theme imports, the language and the mode.
2. If it finds no package or no facts, stop and tell the owner. Offer the skill `astro-setup`. Do not guess a prop.
3. Read the scripts in `package.json` and the test rules of the project. Use its test tool. If it has none, ask before you add one.
4. Run the type check and the build. A wrong prop stops the build, so no browser test for a prop is necessary.
5. Read the facts files of the components on the page. The headings "Accessibility" and "Events" tell what to test.
6. List what the user does on the page, and the states: data, no data and an error.
7. Write 1 test for each item with references/browser.md. Find a part by its role and its name. Do not use a `ui-` class.
8. Assert what the user sees after the action, not that an event came.
9. Add the page checks: the keyboard, the accessibility rules in both modes, and no sideways scroll at 390 px and 320 px.
10. Run the tests against the build, not against the development server.
11. Break the page 1 time and see the test fail. Then put the page back.
12. Report the command and the end of its output. Say which tests did not run.

## Commands

- `facts`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_astro.facts`.
- Add the path of the app when it is not the current folder, such as `--root apps/shop`.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/browser.md](references/browser.md): how to test a page in a browser.
- [examples/page-test.md](examples/page-test.md): a browser test of a page.
- [examples/facts.md](examples/facts.md): the setup before the tests.

## With the other plugins

- For the story tests of a component, use `storybook-kit:storybook-test`. This skill tests a whole page of the built app.

## Limits

- The tests of the library cover the components. Test your page: its texts, its data and its joins.
- A test of the final state does not see a flash of the wrong mode. The `facts` command finds the missing script.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
