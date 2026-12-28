---
description: "Example run of the facts command for the skill react-setup: the same app after the setup."
tags: [example, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Example: `python3 -m ui_react.facts --root tests/fixtures/shop-clean`

The same app after the setup. A test runs this command from the plugin folder and compares the output with this page.

```text
packages: core 0.6.0, css 0.6.0, icons 0.6.0, markdown 0.6.0, react 0.6.0, tokens 0.6.0
framework: react 19.3.1, react-dom 19.3.1
mismatch: none
facts: ../node_modules/@odere-pro/ui-components-kit-react/dist/facts/index.md
theme: 0 imports
theme from a layout component: Frame in src/App.tsx:36
page: index.html:2 lang "en", data-mode none, pre-paint script yes, server render no
facts: 0 findings
```

Exit code: 0.

## The script of the mode

This is `tests/fixtures/shop-clean/vite.config.ts` of the plugin. It writes the script in `index.html`. A test compares the 2.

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
