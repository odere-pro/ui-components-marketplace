---
name: svelte-review
description: "Review the pages of a Svelte or SvelteKit app that uses @odere-pro and report the faults first: plain HTML where a component exists, events and snippets that Svelte drops with no error, fixed colours and sizes, wrong heading levels, missing labels, wrong props and more than 1 seal. Use when asked to review, audit or check a page or a Svelte app that uses the @odere-pro components. It changes no file before the owner picks."
allowed-tools: Read, Glob, Grep, Bash(PYTHONPATH=* python3 -m ui_svelte.facts*), Bash(PYTHONPATH=* python3 -m ui_svelte.audit*)
---

# svelte-review

Give a ranked list of faults with a place and a fix. Code finds the mechanical part, and the model judges the rest.

## Steps

1. Run the `facts` command on the app. It prints the installed versions, the path of the facts, the theme imports, the language and the mode.
2. If it finds no package or no facts, stop and tell the owner. Offer the skill `svelte-setup`. Do not guess a prop.
3. Run `audit` on the app, or with `--file` for each page that the owner named. Copy each line.
4. Open each place. Remove a finding that a written rule of the project asks for, and say why.
5. Judge the questions of references/questions.md. Read the facts file of a component before you say that its use is wrong.
6. Rank the list: first what stops a user, then what tells a wrong thing, then the look.
7. Give each finding its path and line, its code, the effect on the user and the smallest fix.
8. Say what you did not check, such as a file with the text `not read`.
9. Stop. Change no file until the owner picks the findings.
10. Correct the picked findings, and run `audit` again.

## Commands

- `facts`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_svelte.facts`.
- `audit`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_svelte.audit`. Add `--file <path>` for 1 page.
- Add the path of the app when it is not the current folder, such as `--root apps/shop`.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/questions.md](references/questions.md): the codes of the command and the questions for the model.
- [examples/audit.md](examples/audit.md): the review of an app with 11 faults.
- [examples/facts.md](examples/facts.md): the setup of the same app.

## With the other plugins

- This skill finds the wrong use of the components. For the design of the screen, such as the order, the words and the states, use `design-principles:design-review`.
- For the stories and the setup of a Storybook, use `storybook-kit:storybook-audit`.

## Limits

- The command `svelte-check` of the Svelte tools checks types. This skill checks the use of the components. Run both.
- The command reads text. It does not open the page, so it finds no fault of the layout.
- It counts the `h1` and the `seal` of a page together with its layouts and its parts. A part that it cannot find is a question for you.
- The facts of the installed version are the only source of a prop, a snippet or an event. If a file does not name it, it does not exist.
