---
description: "Example run of the theme command for the skill svelte-theme: a theme that passes."
tags: [example, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Example: `python3 -m ui_svelte.theme --root tests/fixtures/shop-clean --css src/styles/theme.css`

A theme that passes. A test runs this command from the plugin folder and compares the output with this page.

```text
theme of @odere-pro/ui-components-kit-svelte 0.6.0, with src/styles/theme.css
changed: --ui-color-focus, --ui-color-seal
need | system dark | system light | data-mode dark | data-mode light | pair
 4.5 |       16.44 |        17.65 |          16.44 |           17.65 | text on page
 4.5 |       15.11 |        16.29 |          15.11 |           16.29 | text on surface
 4.5 |       17.32 |        16.29 |          17.32 |           16.29 | text on side
 4.5 |        5.54 |         6.08 |           5.54 |            6.08 | muted on page
 4.5 |        5.09 |         5.61 |           5.09 |            5.61 | muted on surface
 4.5 |        5.83 |         5.61 |           5.83 |            5.61 | muted on side
 4.5 |       10.17 |        11.06 |          10.17 |           11.06 | code option on page
 4.5 |        9.35 |        10.20 |           9.35 |           10.20 | code option on surface
 4.5 |       10.71 |        10.20 |          10.71 |           10.20 | code option on side
 4.5 |       11.07 |        11.06 |          11.07 |           11.06 | code name on page
 4.5 |       10.18 |        10.20 |          10.18 |           10.20 | code name on surface
 4.5 |       11.66 |        10.20 |          11.66 |           10.20 | code name on side
 4.5 |        6.36 |         5.14 |           6.36 |            5.14 | code string on page
 4.5 |        5.85 |         4.74 |           5.85 |            4.74 | code string on surface
 4.5 |        6.70 |         4.74 |           6.70 |            4.74 | code string on side
 4.5 |        5.54 |         6.08 |           5.54 |            6.08 | code comment on page
 4.5 |        5.09 |         5.61 |           5.09 |            5.61 | code comment on surface
 4.5 |        5.83 |         5.61 |           5.83 |            5.61 | code comment on side
 4.5 |        6.35 |         7.46 |           6.35 |            7.46 | on-seal on seal
 4.5 |       13.78 |        15.25 |          13.78 |           15.25 | text on the quiet fill on page
 4.5 |       12.45 |        14.09 |          12.45 |           14.09 | text on the quiet fill on surface
 4.5 |       12.10 |        14.18 |          12.10 |           14.18 | text on the working wash
 4.5 |       11.96 |        14.29 |          11.96 |           14.29 | text on the waiting-for-input wash
 4.5 |       12.93 |        13.58 |          12.93 |           13.58 | text on the error wash
 4.5 |       11.62 |        14.57 |          11.62 |           14.57 | text on the done wash
   3 |        4.36 |         4.68 |           4.36 |            4.68 | edge of a swatch on the error wash
   3 |        3.91 |         5.02 |           3.91 |            5.02 | edge of a swatch on the done wash
 4.5 |       11.11 |        11.52 |          11.11 |           11.52 | title on mesh-spot
   3 |        3.46 |         3.34 |           3.46 |            3.34 | subtle edge on page
   3 |        3.18 |         3.09 |           3.18 |            3.09 | subtle edge on surface
   3 |        3.64 |         3.09 |           3.64 |            3.09 | subtle edge on side
   3 |        5.86 |         6.78 |           5.86 |            6.78 | seal on page
   3 |        5.39 |         6.25 |           5.39 |            6.25 | seal on surface
   3 |        6.17 |         6.25 |           6.17 |            6.25 | seal on side
   3 |        4.50 |         3.61 |           4.50 |            3.61 | aura edge on page
   3 |        4.14 |         3.33 |           4.14 |            3.33 | aura edge on surface
   3 |        4.74 |         3.33 |           4.74 |            3.33 | aura edge on side
   3 |        4.20 |         4.85 |           4.20 |            4.85 | muted icon on the quiet fill on surface
   3 |        3.74 |         3.97 |           3.74 |            3.97 | lead on mesh-spot
   3 |        4.22 |         3.05 |           4.22 |            3.05 | chart context on page
   3 |        4.13 |         3.00 |           4.13 |            3.00 | chart context on surface
   3 |        4.25 |         3.00 |           4.25 |            3.00 | chart context on side
   3 |        7.05 |         9.56 |           7.05 |            9.56 | filled part on track
theme: 43 pairs in 4 states, 0 findings
```

Exit code: 0.
