---
name: svelte-upgrade
description: "Move a Svelte or SvelteKit app to a new version of the @odere-pro packages: read the installed and the new version, the changelogs and the changed facts, change the code and run the checks. Use when asked to update, upgrade or bump @odere-pro packages in a Svelte app, or when it has 2 versions of them. For the upgrade of Svelte or SvelteKit itself, use their guides."
allowed-tools: Read, Glob, Grep, Edit, Write, Bash(PYTHONPATH=* python3 -m ui_svelte.facts*), Bash(PYTHONPATH=* python3 -m ui_svelte.audit*), Bash(PYTHONPATH=* python3 -m ui_svelte.theme*)
---

# svelte-upgrade

Upgrade all `@odere-pro` packages in 1 step, and let the difference of the facts tell what to change.

## Steps

1. Check that git has no open change. The way back is then 1 command.
2. Run the `facts` command on the app. It prints the installed versions, the path of the facts, the theme imports, the language and the mode.
3. If it finds no package or no facts, stop and tell the owner. Offer the skill `svelte-setup`. Do not guess a prop.
4. Run the checks of the app and the `audit` command before the upgrade. Write down each fault that is there now. If you can open the app, keep a picture of its main pages.
5. Copy the facts folder to a temporary folder outside the app. You compare it later.
6. Read the new versions and the changelogs with references/order.md. Make a list of the changes that touch a component of the app.
7. Show the list to the owner, and ask before you install.
8. Install all `@odere-pro` packages of the app in 1 command, with the package manager of the lockfile.
9. Run `facts` again. The line `mismatch` must be `none`, and each package must have 1 version.
10. Compare the old and the new facts folder for each component that the app imports. Change the code for each changed prop, snippet or event.
11. Run `audit`, and run the `theme` command if the app sets a `--ui-` variable. Then run the type check, the build and the tests.
12. Open the main pages and compare them with the pictures of step 4. A new version can change the look with no change of the code. Show each difference to the owner.
13. Report the versions, the changes of the code, the checks and what did not run.

## Commands

- `facts`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_svelte.facts`.
- `audit`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_svelte.audit`. Add `--file <path>` for 1 page.
- `theme`: run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_svelte.theme`. Add `--css <file>` for each CSS file of the app that sets a variable.
- Add the path of the app when it is not the current folder, such as `--root apps/shop`.
- Exit code 0 is a pass, 1 is a finding and 2 is a wrong path. The commands need Python 3.11 or newer.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/order.md](references/order.md): where the changes are written, and the way back.
- [examples/facts.md](examples/facts.md): an upgrade that stopped in the middle: 2 versions of 1 package.

## With the other plugins

- For a new version of Storybook, use `storybook-kit:storybook-migrate`, in a different change.

## Limits

- From version 1.0.0, only a new major version can break the app. An app that starts below 1.0.0 passes versions that can. Read each changelog entry between the 2 versions.
- The commands open no network. They do not know the newest version.
- The skill allows only its Python commands without a question. `npm`, `npx` and the build need the permission of the user.
