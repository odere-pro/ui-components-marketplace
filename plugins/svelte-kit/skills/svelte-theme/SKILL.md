---
name: svelte-theme
description: "Change the colours, spaces, corners, widths and type of the @odere-pro components with the --ui- variables in a Svelte or SvelteKit app, for the dark and the light mode, and compute each contrast ratio in code. Use when asked to brand, recolour or restyle a Svelte app that uses @odere-pro, to change its accent colour, or to check if its colours have enough contrast."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_svelte.facts*), Bash(PYTHONPATH=* python3 -m ui_svelte.theme*)
---

# svelte-theme

Change the `--ui-` variables in 1 file of the app, for both modes, and prove the contrast with a command.

## Steps

1. Run the `facts` command on the app. It prints the installed versions, the path of the facts, the theme imports, the language and the mode.
2. If it finds no package or no facts, stop and tell the owner. Offer the skill `svelte-setup`. Do not guess a prop.
3. Read `theme.md` beside `index.md`. Find each variable by its role, not by its value.
4. Change the smallest set of variables. Never write a style for a `ui-` class: a new version can change it.
5. Put the values in 1 CSS file of the app, with the 3 blocks of references/modes-and-layers.md. Give each colour for both modes. A space, a corner or a width needs 1 value.
6. Change `--ui-color-focus` together with `--ui-color-seal`. Check the text on the seal too.
7. Import the file in the root layout, after the theme. Do not write the blocks in a `<style>` of a page: Svelte limits them to that page.
8. Run the `theme` command with `--css` for that file. Repeat `--css` for each file that sets a variable.
9. Correct each finding: the code and its fix are in references/modes-and-layers.md. Run the command again until it has 0 findings.
10. Copy the ratios of the changed pairs into the answer. Never estimate a ratio.
11. Open a page in both modes. Report what you saw, or say that you did not open it.

## Commands

- `facts`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_svelte.facts`.
- `theme`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_svelte.theme`. Add `--css <file>` for each CSS file of the app that sets a variable.
- Add the path of the app when it is not the current folder, such as `--root apps/shop`.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/modes-and-layers.md](references/modes-and-layers.md): the 3 blocks, the layers and the codes of the command.
- [examples/theme-faults.md](examples/theme-faults.md): a theme with 4 faults.
- [examples/theme-pass.md](examples/theme-pass.md): a theme that passes.

## With the other plugins

- If the owner has no values yet, choose them by role with `design-principles:design-colour`. This skill maps them to the `--ui-` variables and checks the installed pairs.

## Limits

- A ratio comes from the command only. A colour that it cannot read, such as `lab()` or an `oklch()` colour outside sRGB, is a finding and not a pass.
- If no variable changes what the owner wants, say so. Do not reach into the component.
- The command does not read the high contrast setting of the system or the colours of a print page.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
