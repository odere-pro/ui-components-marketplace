---
name: svelte-debug
description: "Find the cause when a part of a page does not work in a Svelte or SvelteKit app that uses @odere-pro: a filter, a button or a table does not show, a text in a component is gone, it has no style, the mode is wrong or flashes, the page answers with error 500, an event does not arrive, or a part shows the data of the last page. Use when something on a page of such an app is missing, is broken, looks wrong or does nothing, also when the request does not name @odere-pro or a component."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_svelte.facts*), Bash(PYTHONPATH=* python3 -m ui_svelte.audit*)
---

# svelte-debug

Go from the symptom to 1 proven cause, and correct the app at that place.

## Steps

1. Write the symptom in 1 sentence: the page, the mode, and if it comes at the first load or after a page change.
2. Run the `facts` command on the app. It prints the installed versions, the path of the facts, the theme imports, the language and the mode.
3. If it finds no package or no facts, stop and tell the owner. Offer the skill `svelte-setup`. Do not guess a prop.
4. If `facts` has a finding, correct it first. A mismatch or a missing theme gives many symptoms.
5. Find the symptom in references/symptoms.md. Do its checks in order, and stop at the first one that is true.
6. If the page answers with error 500, read the log of the server. The message starts with the name of the component. Read its facts file and correct the prop.
7. Run `audit` with `--file` for the page. The codes `SV-12`, `SV-13` and `SV-14` are parts that Svelte drops, or stops at, only when the page runs.
8. Prove the cause: make the smallest change that removes the symptom, and see it go.
9. Correct the app. Do not change a file in `node_modules`, and do not hide the fault with a style for a `ui-` class.
10. Run `facts`, `audit`, the type check and the build again. Report the symptom, the cause, the proof and the fix.
11. If the cause is in the library, stop. Report the version and the smallest page that shows it.

## Commands

- `facts`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_svelte.facts`.
- `audit`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_svelte.audit`. Add `--file <path>` for 1 page.
- Add the path of the app when it is not the current folder, such as `--root apps/shop`.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/symptoms.md](references/symptoms.md): from each symptom to its causes.
- [examples/facts.md](examples/facts.md): a page that stays dark: the last finding is the cause.
- [examples/audit.md](examples/audit.md): a question that does nothing: the code SV-13 names its event.

## With the other plugins

- If the page is right and only the story is wrong, use `storybook-kit:storybook-debug`.

## Limits

- The facts of the installed version are the only source of a prop, a snippet or an event. If a file does not name it, it does not exist.
- The commands read files. For a fault that shows only in the browser, open the page and its console.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
