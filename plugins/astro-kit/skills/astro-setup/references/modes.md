---
description: "The 3 kinds of mode and what each one needs, for the skill astro-setup."
tags: [reference, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# The 3 kinds of mode

Bottom line: pick 1 kind for the whole app. Each kind needs a different setup of the layout file.

| Kind | Pick it when | What the layout needs |
|---|---|---|
| The system decides | The app has no switch | Nothing. The theme reads the setting of the system |
| 1 fixed mode | The app has 1 look only | `data-mode="dark"` or `data-mode="light"` on the `html` element, and no ModeSwitch |
| The user decides | The app has a switch | A ModeSwitch, the script of the mode in the `head`, and no fixed `data-mode` |

## The user decides

The facts file `ModeSwitch.md` holds the props and the needs. The script stands in the `head` as inline text:

```astro
---
import { mode } from '@odere-pro/ui-components-kit-core';
---

<script is:inline set:html={mode.prePaint} />
```

- The script sets the saved mode before the page shows. Without it, a page can flash in the wrong mode.
- `is:inline` is necessary. A script that Astro bundles runs too late.
- The app imports `@odere-pro/ui-components-kit-core`, so `package.json` of the app must name it.

## Check the result

1. Run `facts`. The line `page:` shows the language, the `data-mode` and the script.
2. Set the system to light, and open the page with no saved mode. The page is light.
3. Change the mode with the switch, and load the page again. The page keeps the mode.
