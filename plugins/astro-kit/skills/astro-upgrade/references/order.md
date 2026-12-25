---
description: "Where the changes are written, and the way back, for the skill astro-upgrade."
tags: [reference, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# Read the changes, and keep a way back

Bottom line: the difference of the 2 facts folders is the proof of what changed. A changelog tells why.

## Where the changes are written

| Source | How to read it | What it gives |
|---|---|---|
| The registry | `npm view @odere-pro/ui-components-kit-astro versions` | The versions that exist |
| The changelog | `CHANGELOG.md` in the package folder, if the package holds it | The reason for each change |
| The repository | `npm view @odere-pro/ui-components-kit-astro repository` gives its place | The changelog, when the package does not hold it |
| The facts | `diff -r <old facts> <new facts>` | Each changed prop, slot, event and variable |

If you find no changelog, say so. Then use the difference of the facts.

## What a difference means

| Difference | What to do |
|---|---|
| A prop is gone or has a new name | Change each use of it. The code `AK-08` finds the old name |
| A prop is gone and a new component has it | Use the new component in its place. The old prop gives no error at run time |
| A default value is new | Look at each use that does not set the prop |
| An event has another name or another `event.detail` | Change the listener. No check finds this fault, so test the action |
| A `--ui-` variable is gone | Change the CSS of the app. The code `TH-04` finds the old name |
| A component is new | Do nothing now. Tell the owner if it takes the place of plain HTML |

## The way back

1. Put `package.json` and the lockfile back with git.
2. Install the packages again.
3. Run `facts`, and compare the versions with the ones that you wrote down.
