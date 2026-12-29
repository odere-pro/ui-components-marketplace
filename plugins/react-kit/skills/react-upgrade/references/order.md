---
description: "Where the changes are written, and the way back, for the skill react-upgrade."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Read the changes, and keep a way back

Bottom line: the difference of the 2 facts folders is the proof of what changed. A changelog tells why.

## Where the changes are written

| Source | How to read it | What it gives |
|---|---|---|
| The registry | `npm view @odere-pro/ui-components-kit-react versions` | The versions that exist |
| The changelog | `CHANGELOG.md` in the package folder, if the package holds it | The reason for each change |
| The repository | `npm view @odere-pro/ui-components-kit-react repository` gives its place | The changelog, when the package does not hold it |
| The facts | `diff -r <old facts> <new facts>` | Each changed prop, content, event and variable |

If you find no changelog, say so. Then use the difference of the facts.

## What a difference means

| Difference | What to do |
|---|---|
| A prop is gone or has a new name | Change each use of it. The code `RK-08` finds the old name |
| A prop has the type `Removed` | Use the replacement that its row names. The code `RK-08` finds each use |
| A new prop is `required` | Give it in each use. The code `RK-08` finds each use with no such prop |
| A prop is gone and a new component has it | Use the new component in its place. The old prop gives no error at run time |
| A default value is new | Look at each use that does not set the prop |
| A prop of the table "Slots" has another name | Change the prop. The code `RK-12` finds the old name |
| An event has another name | Change the `on` prop. The type check finds the old name |
| An event has another `event.detail` | Change the listener, and test the action |
| A `--ui-` variable is gone | Change the CSS of the app. The code `TH-04` finds the old name |
| A `--ui-` variable has a new value | Look at the pages. If the owner wants the old look, set the old value in the CSS of the app |
| `@odere-pro/ui-components-kit-core` has no such function or type now | Read its changelog. Only the type check finds the old import |
| The name of a control is new, such as the name of the mode switch | Search the tests and the help pages of the app for the old name |
| A component is new | Do nothing now. Tell the owner if it takes the place of plain HTML |

## The way back

1. Put `package.json` and the lockfile back with git.
2. Install the packages again.
3. Run `facts`, and compare the versions with the ones that you wrote down.
