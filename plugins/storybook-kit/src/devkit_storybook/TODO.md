---
description: "Open items of devkit_storybook."
tags: [todo, devkit_storybook]
timestamp: 2026-12-22T12:00:00Z
---

# TODO: devkit_storybook

**Bottom line:** 7 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| `facts` does not follow a variable in the main file, such as `addons: shared` | A regex reads one file. A parser needs a package, and plugin code uses the standard library only | owner |
| `QA-01` reports each part of a component that has no story of its own | The import check cannot tell a private part from a public component. A project setting could name the folders to skip | owner |
| The other patterns of the migration guide have no rule | Words such as `toolsets` match code that is not Storybook code. Each one needs a check with more than one pattern | owner |
| `states` does not read a value that a helper function gives, or a type such as `VariantProps<typeof x>` and `(typeof list)[number]` | Each form needs its own reader. The line `type not read` names the prop | owner |
| `states` does not read `.stories.svelte` files and Vue props | Each one needs its own reader. The skills say to read them by hand | owner |
| `states` gives `not proven` for each story with a `render` | A reader of markup can accept the form `<Button {...args} />` and nothing else | owner |
| No job runs the age check `SC-06` | The gate is deterministic, so a person or a scheduled job must run `sources --today <date>` | owner |
