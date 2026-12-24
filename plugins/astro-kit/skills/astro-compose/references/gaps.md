---
description: "What to do when the facts do not cover a need, and how a grid keeps its width, for the skill astro-compose."
tags: [reference, astro-kit]
timestamp: 2026-12-23T16:00:00Z
---

# Gaps and grids

Bottom line: say each gap to the owner, fill it with plain code of the app, and give each grid the column `minmax(0, 1fr)`.

## When the facts do not cover the need

An example is a filter for a table that has a button in each row. The FilterBar reads a DataTable, and a DataTable holds text only.

1. Write the gap in 1 sentence: the need, and the facts file that does not cover it.
2. Look for a different part or pattern in `index.md` that gives the user the same result.
3. If no part fits, write the behaviour in the app. Use the parts of the library for each control, and give the app its own `id` and `data-` attributes.
4. Do not read the source of the package to find an attribute, a class or an event that the facts do not name. The next version can remove it with no notice.
5. Name the gap in the report. The library can then add the part.

## The width of a grid

A grid column grows with its widest content. A table inside a `Section` or a `Card` of that grid then makes the page wider than a phone, and `1fr` does not stop it.

```css
.blocks {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--ui-space-7);
}
```

- The table then scrolls in its own box, and the page keeps its width.
- A table that is a direct child of the grid is not affected. Set the column all the same, because a later change can add an element around it.
- The command `audit` finds this fault in 1 file with the code `AK-10`. It does not find a grid of the layout around a table of the page.
- Measured at 390 px in Chromium: the page was 805 px wide with no column, 820 px with `1fr`, and 379 px with `minmax(0, 1fr)`.
