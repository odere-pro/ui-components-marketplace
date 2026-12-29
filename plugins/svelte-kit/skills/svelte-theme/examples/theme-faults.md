---
description: "Example run of the theme command for the skill svelte-theme: a theme with 4 faults."
tags: [example, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Example: `python3 -m ui_svelte.theme --root tests/fixtures/shop-faults --css src/styles/theme.css`

A theme with 4 faults. A test runs this command from the plugin folder and compares the output with this page.

```text
theme of @odere-pro/ui-components-kit-svelte 0.6.0, with src/styles/theme.css
changed: --ui-color-muted, --ui-color-on-seal, --ui-color-seal
need | system dark | system light | data-mode dark | data-mode light | pair
 4.5 |       16.44 |        17.65 |          16.44 |           17.65 | text on page
 4.5 |       15.11 |        16.29 |          15.11 |           16.29 | text on surface
 4.5 |       17.32 |        16.29 |          17.32 |           16.29 | text on side
 4.5 |           ? |            ? |              ? |               ? | muted on page
 4.5 |           ? |            ? |              ? |               ? | muted on surface
 4.5 |           ? |            ? |              ? |               ? | muted on side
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
 4.5 |        4.37 |         4.37 |           4.37 |            8.02 | on-seal on seal
 4.5 |       13.78 |        15.25 |          13.78 |           15.25 | text on the quiet fill on page
 4.5 |       12.45 |        14.09 |          12.45 |           14.09 | text on the quiet fill on surface
 4.5 |       12.10 |        14.18 |          12.10 |           14.18 | text on the working wash
 4.5 |       11.96 |        14.29 |          11.96 |           14.29 | text on the waiting-for-input wash
 4.5 |       12.93 |        13.58 |          12.93 |           13.58 | text on the error wash
 4.5 |       11.62 |        14.57 |          11.62 |           14.57 | text on the done wash
   3 |           ? |            ? |              ? |               ? | edge of a swatch on the error wash
   3 |           ? |            ? |              ? |               ? | edge of a swatch on the done wash
 4.5 |       11.11 |        11.52 |          11.11 |           11.52 | title on mesh-spot
   3 |        3.46 |         3.34 |           3.46 |            3.34 | subtle edge on page
   3 |        3.18 |         3.09 |           3.18 |            3.09 | subtle edge on surface
   3 |        3.64 |         3.09 |           3.64 |            3.09 | subtle edge on side
   3 |        4.09 |         3.97 |           4.09 |            7.29 | seal on page
   3 |        3.76 |         3.66 |           3.76 |            6.72 | seal on surface
   3 |        4.31 |         3.66 |           4.31 |            6.72 | seal on side
   3 |        4.50 |         3.61 |           4.50 |            3.61 | aura edge on page
   3 |        4.14 |         3.33 |           4.14 |            3.33 | aura edge on surface
   3 |        4.74 |         3.33 |           4.74 |            3.33 | aura edge on side
   3 |           ? |            ? |              ? |               ? | muted icon on the quiet fill on surface
   3 |           ? |            ? |              ? |               ? | lead on mesh-spot
   3 |        4.22 |         3.05 |           4.22 |            3.05 | chart context on page
   3 |        4.13 |         3.00 |           4.13 |            3.00 | chart context on surface
   3 |        4.25 |         3.00 |           4.25 |            3.00 | chart context on side
   3 |        7.05 |         9.56 |           7.05 |            9.56 | filled part on track
TH-01 src/styles/theme.css:3, src/styles/theme.css:2 on-seal on seal is 4.37 and needs 4.5, in system dark, system light, data-mode dark: --ui-color-on-seal #ffffff and --ui-color-seal #7a5cff
TH-02 src/styles/theme.css:4 cannot read the value `lab(70% 0 0)` of --ui-color-muted, so there is no ratio for edge of a swatch on the done wash, edge of a swatch on the error wash, lead on mesh-spot, muted icon on the quiet fill on surface, muted on page, muted on side, muted on surface
TH-04 src/styles/theme.css:5 --ui-color-acent is not a variable of the installed theme
TH-05 --ui-color-seal has 2 values for the light mode: #7a5cff in system light; #4b2bd6 in data-mode light, data-mode light with the system in dark
theme: 43 pairs in 4 states, 4 findings
```

Exit code: 1.
