---
description: "The 3 blocks, the layers and the codes of the command, for the skill svelte-theme."
tags: [reference, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# The blocks, the layers and the codes

Bottom line: write each colour in 3 blocks. The first is the dark mode, and the 2 others are the light mode.

```css
:root {
  --ui-color-seal: #6f8cff;
}

@media (prefers-color-scheme: light) {
  :root:not([data-mode]) {
    --ui-color-seal: #2b46c8;
  }
}

[data-mode='light'] {
  --ui-color-seal: #2b46c8;
}
```

- A size, such as a space, a corner or a width, is the same in both modes. Write it 1 time, on `:root` or on the element that it changes.
- The second block is for a page that follows the system. The third block is for a page with `data-mode="light"`.
- If the 2 light blocks differ, the user sees 2 light modes. The code `TH-05` finds it.
- The theme is in cascade layers. A style of the app with no layer wins over it, also with a weaker selector.
- A style of the app in a layer can lose. Then the command shows the old value.
- Keep the blocks in a `.css` file that the root layout imports. In a `<style>` of a component, Svelte changes the selector `[data-mode='light']`, and it matches nothing. It asks for `:global`.

## The codes of the command `theme`

| Code | What it means | The fix |
|---|---|---|
| `TH-01` | A pair is below the ratio that it needs | Make the front lighter or darker, or change the ground |
| `TH-02` | The command cannot read the value, or an `oklch()` colour is outside sRGB | Write the colour as hex, `rgb()`, `hsl()` or `oklch()`. If it is outside sRGB, lower its chroma |
| `TH-03` | The command cannot say where the rule of a colour works | Put the value on `:root` or in 1 of the 3 blocks |
| `TH-04` | The installed theme has no such variable | Correct the name with `theme.md` |
| `TH-05` | 1 mode has 2 values | Make the blocks equal |
| `TH-06` | An imported file is not there | Correct the path, or give the file with `--css` |

## Pick the change

- Text on a fill needs 4.5. An edge, an icon and a chart mark need 3. The table shows the need of each pair.
- 1 accent for both modes is often too dark for the one or too light for the other. Give 2 values.
- Change the text on the fill when the brand colour must stay.
