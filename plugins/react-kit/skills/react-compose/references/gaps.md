---
description: "What to do about a gap in the facts, the width of a grid and the columns of a table, for the skill react-compose."
tags: [reference, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Gaps, grids and tables

Bottom line: say each gap to the owner, and fill it with plain code of the app. Give each grid the column `minmax(0, 1fr)`, and put the main columns of a table first.

## When the facts do not cover the need

An example is a table that the user sorts with a press on a column heading. The facts of the DataTable and the Table name no sort.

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

- In the prop `style`, write `gridTemplateColumns: 'minmax(0, 1fr)'`.
- The table then scrolls in its own box, and the page keeps its width.
- A table that is a direct child of the grid is not affected. Set the column all the same, because a later change can add an element around it.
- The command `audit` finds this fault with the code `RK-10`, also when the grid is in a CSS file. It does not find a grid of `App.tsx` around a table of the page.
- Measured on 2026-12-27 at 390 px in Chromium, with version 0.5.0. The page was 460 px wide with no column, 460 px with `1fr`, and 379 px with `minmax(0, 1fr)`.

## The columns of a table on a phone

A wide table scrolls in its own box. The page keeps its width, but the user does not see the last columns.

- Put the column that the user decides with, such as the status, directly after the name of the row.
- Keep the texts of the cells and the buttons short. "24 Dec" needs less width than "24 Dec 2026".
- Open the page at 390 px. If a column of the main task is not in view, move it to the left.
- Measured on 2026-12-27 at 390 px in Chromium, with the same table of the other packages of the library. A status in column 3 was in view. A status in column 5 was cut off or not in view.
