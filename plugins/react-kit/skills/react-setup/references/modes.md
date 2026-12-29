---
description: "The 3 kinds of mode and what each one needs, for the skill react-setup."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# The 3 kinds of mode

Bottom line: pick 1 kind for the whole app. Each kind needs a different setup of the document.

| Kind | Pick it when | What the app needs |
|---|---|---|
| The system decides | The app has no switch | Nothing. The theme reads the setting of the system |
| 1 fixed mode | The app has 1 look only | `data-mode="dark"` or `data-mode="light"` on the `html` element, and no ModeSwitch |
| The user decides | The app has a switch | A ModeSwitch, the script of the mode in the `head`, and no fixed `data-mode` |

## The user decides

The facts file `ModeSwitch.md` holds the props and the needs. The place of the script depends on who draws the document.

### A server draws the page

The component that draws the `html` element writes the script in the `head`:

```tsx
import type { ReactNode } from 'react';
import { mode } from '@odere-pro/ui-components-kit-core';

export default function Document({ children }: { children: ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: mode.prePaint }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
```

- The script sets the saved mode before the page shows. Without it, a page can flash in the wrong mode.
- The script changes the `html` element before React reads it. `suppressHydrationWarning` tells React that the difference is right.

### Only the browser draws the page

The ModeSwitch sets the saved mode when React draws it. The empty page before that can show the other mode for a moment. To remove this flash with Vite, let `vite.config.ts` write the script in `index.html`:

```ts
import { mode } from '@odere-pro/ui-components-kit-core';
import react from '@vitejs/plugin-react';
import { defineConfig, type Plugin } from 'vite';

const savedMode: Plugin = {
  name: 'saved-mode',
  transformIndexHtml: () => [{ tag: 'script', children: mode.prePaint, injectTo: 'head-prepend' }],
};

export default defineConfig({ plugins: [react(), savedMode] });
```

A `<script>` that a component draws in the browser does not run. So do not put this script in `App.tsx`.

## The packages

- The app imports `@odere-pro/ui-components-kit-core`, so `package.json` of the app must name it.
- If a Vite app renders on a server, set `ssr: { noExternal: [/^@odere-pro\/ui-components-kit-/] }` in `vite.config.ts`. Node.js cannot read the CSS imports of the packages.

## Check the result

1. Run `facts`. The line `page:` shows the language, the `data-mode` and the script.
2. Set the system to light, and open the page with no saved mode. The page is light.
3. Change the mode with the switch, and load the page again. The page keeps the mode.

## Two mistakes

- A label that names an action or the light mode. The switch is a button that is pressed in the dark mode, so its label names the dark mode.
- 1 script for 2 jobs. On a page that a server renders, a layout with side columns that the user can change needs its own script in the `head`. The heading "Needs" of the layout names it, and `facts` prints a finding when the app does not have it.
