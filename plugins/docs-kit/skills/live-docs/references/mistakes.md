---
description: "The typical mistakes of earlier live docs sessions, each with its rule and the check or the look that finds it."
tags: [reference, docs-kit]
timestamp: 2026-12-29T23:30:00Z
---

# Mistakes

Bottom line: earlier sessions made 48 typical mistakes. A site passed 104 browser tests and still had 8 drifts from the idea. A green check does not prove the idea, so do the looks too.

## How to read the tables

- The rows 1 to 48 are the typical mistakes, in 6 groups. The rows D-1 to D-8 are the drifts, and P-1 to P-7 are faults of the process. The rows R-1 to R-4 are faults of the first run of this skill.
- The rows G-1 to G-8 are gaps of kit 1.0.0. They are tasks for the kit, and no mistake of a site.
- The last column names a code only when the code finds the mistake. The codes are from `spec`, `check`, `blocks` and `pages`.
- A row with no code needs a look by a person. Do the look, and name it in the report.
- [choose-a-block.md](choose-a-block.md) has the good and the bad choice for the rows 1 to 13.

## Choice of a component

| Mistake | Rule | What finds it |
|---|---|---|
| 1. A code block as a plain `pre` with no copy control | [Code and commands](choose-a-block.md#code-and-commands) | SH-12 |
| 2. The copy button in its own row above the block | [Code and commands](choose-a-block.md#code-and-commands) | A picture of a code block |
| 3. A CopyButton with `labelHidden` in a table cell | [Code and commands](choose-a-block.md#code-and-commands) | SH-10 in a `command-reference` section. The browser at 375 px for another table |
| 4. Commands that a reader runs, left as inline code | [Code and commands](choose-a-block.md#code-and-commands) | SH-10 for a row of the commands. A person for a command in a sentence |
| 5. Own code for the side columns and an own grid | [The shell](choose-a-block.md#the-shell) | SH-01, SH-14 |
| 6. A local PartMenu, PartEnd, PageFoot, copy control and code colours, while kit 1.0.0 has them | [The shell](choose-a-block.md#the-shell) | SH-04 and SH-08 for a missing PartMenu or PageFoot of the kit. A person for the other parts |
| 7. The same icon for both column buttons, then chevrons | [The shell](choose-a-block.md#the-shell) | SH-14 for an own control. A picture in both modes for the icon |
| 8. A chart with the measured value on the target line and no numbers on the bars | [Content](choose-a-block.md#content) | A picture of the chart at 1440 and 320 px |
| 9. Warnings as plain sentences | [Content](choose-a-block.md#content) | A search for "do not" outside a Callout, then a person |
| 10. The note of a row far below the press, with no ID and no close control | [Content](choose-a-block.md#content) | The browser: press a row |
| 11. A Kicker and a Lead on each part. A ModeSwitch with 4 texts | [The shell](choose-a-block.md#the-shell) | A picture next to the model site |
| 12. The CSS of the site changed values of the kit | [Values and names](choose-a-block.md#values-and-names) | SH-13 |
| 13. Guessed names of an icon and of a behaviour file | [Values and names](choose-a-block.md#values-and-names) | The build of the app. BL-01 only for a component of a block |

## Spec or plan

| Mistake | Rule | What finds it |
|---|---|---|
| 14. 1 rule for short cells and no rule for long cells: columns of 79 to 112 px | A spec gives the short case, the long case and the widths. See [spec.md](spec.md#acceptance-lines) | The note of `spec`, for a vague word only. The owner for the rest |
| 15. A review and a plan with no look at a phone width | Name 1440 and 375 px and both modes, and look at each | The browser at 375 px |
| 16. An unclear request on the numbers of the titles: "do you understand the fix I want?" | The spec shows the result: "1." in the title, "1.1" in the sections and the Toc | SH-02 for a number that differs. A picture for the form |
| 17. Answers that were older than the verdicts of the owner | Read [the verdicts](layout.md#the-verdicts-of-the-owner) first. The newest verdict wins | The owner |
| 18. Start widths of 248 and 198 px, too small for the labels | Measure the longest label. The kit starts at 277 and 307 px | The browser at 1440 px |
| 19. The example of the kit copied with no `rightWideOnly`: the section list shows 2 times | PartMenu and `rightWideOnly` go together | SH-01 |

## Content and facts

| Mistake | Rule | What finds it |
|---|---|---|
| 20. The same table or diagram in 2 places | 1 home for each fact. Link from the second place | SP-07 for the same block and source. A person for the text |
| 21. A placeholder such as `<repo URL>` in a command to copy | A copied command works as it is | LD-16 |
| 22. The API table showed only the status 200 | The export sends real requests and compares with the schema | A test of the project. No code of the plugin |
| 23. No part for the API and the MCP server: "Where are MCP, API docs?" | Always cover the command line, the API and MCP. Say what does not exist | SP-10 |
| 24. 3 names of the product. No description and no tags for a shared link | 1 module with the name feeds the tab, the label, the foot and the tags | LD-1 for a page with no title or description. A person for the names and the tags |
| 25. Download links for data files, old parts and "Next steps" on the site | No data downloads. Only the agreed parts | SP-03 for a part that is not in the thread. The owner for a download link |
| 26. Wrong reading times. "Part 1 of 6" on the landing area | Compute from the data. No part is current on the landing area | The browser at the top of the page |
| 27. The check passed a wrong result number that stood in another place of the page | Check the value next to its name | LD-28 |
| 28. An example text that the data file contradicted | Each sentence has a source file | SP-06 for a section with no source. LD-28 for a result. A person for other text |

## Layout, move, accessibility

| Mistake | Rule | What finds it |
|---|---|---|
| 29. No search on a long page. A dialog inside a closed column cannot open | SearchDialog with Command+K. 1 opener is in the left column, and 1 is outside it | SH-11 |
| 30. Focus faults: a frame around a whole part, a frame on the edge after a drag, a ring that `overflow: hidden` cuts | The ring on the title only. Test the focus after a pointer and after a key | A browser test with a pointer and with a key |
| 31. Items of a side column on 2 lines. Table heads on 2 lines. Cells in the centre | 1 line with "…" and a `title`. Cells align on the first line | The browser at 1440 and 375 px |
| 32. Inline code that looks smaller. Sources as 1 long paragraph | Code keeps the size of the text. Sources are a numbered list | A picture |
| 33. No landing area: the page started inside part 1 | PageTitle, 1 sentence and start cards before part 1 | SH-05, SP-08 |
| 34. No link on a heading, no ID on a question or a row, an address that did not scroll | A `#` link on each heading, stable IDs | LD-29 for a link with no target. The browser for the scroll |
| 35. Diagram text of about 3 px on a phone. A dark drawing in the light mode | A smallest width, its own scroll box, "Open large", colour variables | The browser at 375 px, in both modes |
| 36. The right column hidden under 1,266 px with no other form. No page foot with the commit | PartMenu, PageFoot with the commit and the date | SH-04, SH-08, LD-30 |

## Build and publish

| Mistake | Rule | What finds it |
|---|---|---|
| 37. GitHub Pages was off: the deploy failed with 404 | Read the setting before the merge. The source is GitHub Actions | `gh` reads the setting. No code of `pages` |
| 38. The only workflow ran after a push to `main`, so a pull request had no check | Build and test on each pull request. Deploy only on `main` | PG-02, PG-03 |
| 39. Links written by hand missed the sub-folder: 404 for `diagrams/*.svg` | Each link and `src` goes through 1 base helper | LD-29 with `--base`. PG-06 for a wrong `base` |
| 40. A strict policy broke: inline style, a `class` 2 times, styles of the highlighter | `inlineStylesheets: 'never'`, `assetsInlineLimit: 0`, classes, head scripts as files | LD-33 for an inline script or style. The console of the browser for the rest |
| 41. The saved widths and the mode share 1 host for all project sites | Use the keys of the kit | A person, with 2 project sites on 1 host |
| 42. A pin on a kit version that npm did not have yet | Read the version on npm before the pin | The install stops |

## Tests and process

| Mistake | Rule | What finds it |
|---|---|---|
| 43. Picture baselines come only from Linux CI: each change of the look gave a red run | Plan the baseline commit, or keep pictures out of the gate | The first red run. Decide it in the plan |
| 44. Tests missed what a picture found. A first test was too weak | Look at each state. Show each test fail first | A picture of each state. The output of the test that failed first |
| 45. Claims with no proof: a push with a failed test, a fix reported as done | Report only what the output of a command proved | The owner, when a report has no output |
| 46. An old or wrong checkout: local `main` 40 commits behind | Fetch and read `origin/main`. Use absolute paths | `git fetch`, then `git status` |
| 47. The kit plugins were not on in the repository. New skills load only in a new session | The skill runs `blocks` before it writes a page, and stops if the package is missing | BL-02 for a missing package. A person for a plugin that is not on |
| 48. Local run faults: a port in use, the server of another project stopped | An own port. Stop only your own process | A person: read which process has the port |

## The 8 drifts of an earlier session

| Mistake | Rule | What finds it |
|---|---|---|
| D-1. 7 parts, each on its own page, with previous and next buttons | 1 scroll page for the whole thread, with no previous and no next button. See [thread.md](thread.md) | SP-03, SH-06, SH-07 |
| D-2. A part with the title "Reference" | The title of part 4 is "Documentation" | SP-04 |
| D-3. A part with the title "Questions" | The title of part 5 is "FAQ" | SP-04 |
| D-4. A row of the commands opens for its arguments, but the command does not copy | [The table of the commands](choose-a-block.md#the-table-of-the-commands) | SH-10 |
| D-5. The progress bar, the links and the mode button directly under the part list | [The foot of the left column](layout.md#the-foot-of-the-left-column) is at the bottom | SH-09 for the box and the order. The browser at 1440 px for the place |
| D-6. Only the repository link in the left column. The link of the owner is missing | `[[link]]` in the spec. Ask for the links in the 1 summary | The note of `spec`. SH-09 for a link of the spec that is not on the page |
| D-7. The icons of the buttons of the side columns show the wrong state | [The buttons of the side columns](layout.md#the-buttons-of-the-side-columns), as the Frame draws them | SH-14 for an own control. A browser test of `aria-expanded`. A picture of the icon in both modes and both states |
| D-8. The mode button shows the text "Dark mode", and the owner wants an icon only | [The mode button](layout.md#the-mode-button) | SH-09 for text that shows or a missing name. A picture for the icon |

## Gaps of kit 1.0.0

A site of an earlier session filled each gap with local code. Name each gap that the site fills in the report, and make no check hide it.

| Gap | Rule | What finds it |
|---|---|---|
| G-1. The ModeSwitch has no icon form, and the icon package has no moon and no sun | A kit gap. Fill it with the steps and the CSS of [the mode button](layout.md#the-mode-button). The pressed button has no fill | SH-09 |
| G-2. The Frame has no foot for the left column | A kit gap, local code is permitted here. See [the foot](layout.md#the-foot-of-the-left-column) | SH-09 for the box. The browser for the place |
| G-3. The button of an open side column is filled as a whole | A kit gap. Fill it with the CSS of [the buttons](layout.md#the-buttons-of-the-side-columns): the owner refused the filled button | A picture in both modes and both states |
| G-4. The PartNav does not scroll to the current part on a phone | A kit gap, local code is permitted here | The browser at 375 px |
| G-5. The glass top bar has no solid form | A kit gap, local code is permitted here | A picture at 375 px in both modes |
| G-6. Escape on an open row does not close its note | A kit gap, local code is permitted here | The browser: open a row, then press Escape |
| G-7. The landing area shows "Part 1 of 7" | A kit gap. Fill it: give the ProgressBar no `detail` and no `detailTemplate`. See [the foot](layout.md#the-foot-of-the-left-column) | The browser at the top of the page |
| G-8. The AppNav sets no `title` for a label that is cut | A kit gap. Fill it with the CSS and the script of [the items](layout.md#the-items-of-a-side-column) | The browser at 1440 px: hover a cut label |

## Faults of the first run of this skill

A new session made a site with this skill from the request "make live docs for this repository". The site passed each check of the code, and a look at 375 px found 2 faults. A later look at each document page found R-4.

| Mistake | Rule | What finds it |
|---|---|---|
| R-1. The CSS of the foot had no rule for a narrow Frame. The bar at the top showed a part of the left column only | [The left column](layout.md#the-left-column) with its 2 forms | The browser at 375 px |
| R-2. No name of the site and no search button in the left column | [The left column](layout.md#the-left-column) | SH-09 and SH-11 |
| R-3. No browser was there, and the site was not looked at | Say it first in the summary, and name each width that nobody saw | A person |
| R-4. The foot stopped above the bottom padding of the left column. A long list of documents showed under the foot, and the foot hid a part of the last line | The 3 lines with `--ui-space-6` in [The left column](layout.md#the-left-column) | The browser at 1280 px, on a document page with a list that is longer than the screen |

## Faults of the process

| Mistake | Rule | What finds it |
|---|---|---|
| P-1. GitHub Pages was on with the source "Deploy from a branch": a second build can replace the site with the README | Read the setting back after the change. The source is GitHub Actions | `gh`, before and after the change |
| P-2. The first merge was the first real test of the workflow | See row 38 | PG-02 |
| P-3. An older pull request with the old design was merged while the rework went on | List the open pull requests before a rework, and tell the owner about each one | `gh`, then the owner |
| P-4. The commit signing asked for an approval 3 times and blocked the push | Ask the owner. Never turn signing off | The owner |
| P-5. The session stopped the web server of another project on a port it wanted | See row 48 | A person |
| P-6. Nobody looked at the live site on a phone width | See row 15 | The browser at 375 px |
| P-7. The site was compared with a spec in general words, and never with a picture of the model site | Put 3 pictures next to the model site: the left column, the commands table, the top of the page | A picture next to the model site |
