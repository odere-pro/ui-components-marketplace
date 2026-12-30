---
description: "Example run of the check command for the skill live-docs-check: a site with 4 faults of shape."
tags: [example, docs-kit]
timestamp: 2026-12-30T04:00:00Z
---

# Example: `python3 -m ui_docs check --site tests/fixtures/docs-shape-faults/web/dist --spec tests/fixtures/docs-shape-faults/web/live-docs.toml --base /store-orders`

The check of a site with 4 faults of shape. The parts are in a wrong order, and the page has no progress bar and no right column. Each part has an `h1`. A test runs this command from the plugin folder and compares the output with this page.

```text
LD-1 index.html:1 the page has 6 h1 elements, and it needs 1
SH-01 index.html:13 the Frame has no right column, and the page needs 2 side columns
SH-03 index.html:16 the page has no ProgressBar for the reading progress
SH-09 index.html:16 the left column has no ProgressBar
SH-02 index.html:57 the page has the parts 1 #how-it-works, 2 #idea, 3 #architecture, 4 #docs, 5 #faq, and the spec has 1 #idea, 2 #how-it-works, 3 #architecture, 4 #docs, 5 #faq
SH-04 index.html:57 the part 1 has 0 Toc elements, and it needs 1
SH-05 index.html:59 an h1 is outside the PageTitle, and the landing has the only h1
SH-04 index.html:76 the part 2 has 0 Toc elements, and it needs 1
SH-05 index.html:78 an h1 is outside the PageTitle, and the landing has the only h1
SH-04 index.html:111 the part 3 has 0 Toc elements, and it needs 1
SH-05 index.html:113 an h1 is outside the PageTitle, and the landing has the only h1
SH-04 index.html:126 the part 4 has 0 Toc elements, and it needs 1
SH-05 index.html:128 an h1 is outside the PageTitle, and the landing has the only h1
SH-04 index.html:234 the part 5 has 0 Toc elements, and it needs 1
SH-05 index.html:236 an h1 is outside the PageTitle, and the landing has the only h1
not checked: LD-28, because --data is not given
not checked: LD-30, because --root is not given
docs check: 3 pages, 15 findings, 2 checks not run
```

Exit code: 1.

## How to read it

- 1 fault can give more than 1 line. The missing right column gives `SH-01`, and `SH-04` for each part that has no list of its sections.
- `SH-09` follows from the missing progress bar: the foot of the left column needs it.
- `LD-1` counts the 6 `h1` elements of the page, and `SH-05` names the 5 that are in a part. Correct each heading level 1 time.
