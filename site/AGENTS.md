---
description: "The live docs site of the marketplace: an Astro app with the @odere-pro components that shows the facts of the repository on 1 page."
tags: [agents, docs]
timestamp: 2026-12-30T11:10:00Z
---

# site

**Bottom line:** the site shows the repository on 1 scroll page, and each fact comes from a data file that `make site-facts` writes.

## Why

- The owner wants live docs that stay in step with the code. The skill `docs-kit:live-docs` made the site.
- `live-docs.toml` is the spec of the site. The command `spec` of `docs-kit` checks it.

## How

1. Run `npm ci` in this folder 1 time.
2. Run `make site` from the root. It writes `src/data/*.json`, then builds `dist`.
3. Check the build with the command `check` of `docs-kit`, with `--base /ui-components-marketplace`.

- Do not write a count, a command or a version in a page file. The export reads it from its source.
- The text of a section is in `src/text`. The order of the parts and the sections is in `src/lib/page.ts`, and it must match `live-docs.toml`.
- The site has local code for 5 gaps of kit 1.0.0, in `src/styles/site.css` and the 2 page files:
  - the foot of the left column;
  - the mode button with an icon and no fill;
  - no progress text on the landing area;
  - the icon of a column button, which shows the state in place of a fill;
  - 1 line for each item of the document list, with the full name in `title`.
- The site does not fill these gaps: Escape does not close an open row, and a long command wraps in its cell.
- The links of the left column are in `live-docs.toml` and in `src/lib/page.ts`. Change both: `check` finds a link of the spec that is not on the page.
