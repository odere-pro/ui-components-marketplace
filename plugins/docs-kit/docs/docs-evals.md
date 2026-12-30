---
description: "Record of the evals of docs-kit: the results of each version, the cost and the limits."
tags: [eval, docs-kit, docs]
timestamp: 2026-12-29T22:27:02Z
---

# Evals of docs-kit

Bottom line: no eval case ran with a model for `docs-kit`. In a clean room, 2 runs made 2 sites with the fixed thread. They found 1 fault of the reference. The plugin has 21 cases for its 3 skills. 6 of them came from `astro-kit`, and their last run was with the old skill `astro-docs`.

## Version 0.1.0: no run

- A run costs money, so the owner starts it (hard rule 11 of the repository).
- Each scaffold ran 1 time with no model. Each one gives the start state that its case needs.
- The 6 cases from `astro-kit` changed their names, their skill name and their command patterns. No model ran with the new text.

| Skill | Case | What it asks |
|---|---|---|
| `live-docs` | `live-docs-trigger`, `live-docs-trigger-life-docs`, `live-docs-trigger-explain` | 3 requests with different words start the skill |
| `live-docs` | `live-docs-no-trigger`, `live-docs-no-trigger-readme` | A page with a privacy text and a shorter README do not start it |
| `live-docs` | `live-docs-one-shot` | A whole site with no question: the spec in the fixed order, the 5 parts of the shell, and no number in a page |
| `live-docs` | `live-docs-thread-library` | A library with no API and no results: the order holds, and the site says what does not exist |
| `live-docs` | `live-docs-blocks` | 8 needs, and the right block for each one |
| `live-docs` | `live-docs-svelte`, `live-docs-react` | The site is in the library of the app, with no Astro file |
| `live-docs` | `live-docs-behaviour`, `live-docs-gap`, `live-docs-old-version` | 2 parts from data files, a project with no API, and a package that is too old |
| `live-docs-check` | `live-docs-check-trigger`, `live-docs-check-no-trigger` | "Are our live docs still true?" starts the skill, and a spelling check does not |
| `live-docs-check` | `live-docs-check-faults`, `live-docs-check-shape` | 7 planted faults of facts and 4 planted faults of shape, with no changed file |
| `live-docs-publish` | `live-docs-publish-trigger`, `live-docs-publish-no-trigger` | The live docs start the skill, and "Deploy my React app to GitHub Pages" does not |
| `live-docs-publish` | `live-docs-publish-ready` | The workflow and the 404 page, 1 question, and no push before the yes |
| `live-docs-publish` | `live-docs-publish-other-use` | A Pages workflow of another site: the skill stops and changes nothing |

## Version 0.1.0: 2 runs in a clean room, no eval harness

Model: `claude-opus-5-5`, on 2026-12-30, 1 new session in a copy of each of 2 repositories. The only request was "make live docs for this repository". The 2 runs cost 10.82 USD. 1 run of each shows what the skill does. It does not measure the skill.

| Repository | What the session made | `check` with the spec | In a browser |
|---|---|---|---|
| A service with an API and an MCP server | 4 parts and 14 sections on 1 page, and 35 document pages. 62 commands, each with an InlineCommand | 0 findings | 1440 px: right. 375 px: the bar at the top cut the left column |
| A lab with no API | 4 parts and 13 sections on 1 page, and 6 document pages. The page says that no API and no MCP server exist | 1 finding: no outside link, because the copy has no remote | 1440 px: right. 375 px: the bar shows the part list only |

- Each session started the skill with no other word, asked no question before the build, and gave 1 summary. Each summary asked for the links of the owner.
- The fault at 375 px came from the reference `layout.md`: its CSS had no rule for a narrow Frame. The reference has the rule now.
- The first site had no name and no search button in the left column. `SH-09` and `SH-11` find that now.
- A change by hand in the first site proves the corrected CSS: the bar has 1 line at 375 px. No new session ran with the corrected reference.
- The copy to the clipboard was not proven in these 2 runs. The next section has that check.

## Version 0.1.0: the corrected site in a browser, no model

On 2026-12-30, a browser showed the first site with the corrected CSS of `layout.md`. No model ran, so the cost is 0 USD. A change by hand made the site, not a new session.

| Check | Result |
|---|---|
| 1280 px, the page of the parts | 2 side columns of 278 px and 307 px, and a main column of 684 px. The 2 column buttons show. The page has no sideways scroll |
| 800 px, the page of the parts | The left column is a bar of 55 px with the part list button, the search button and the mode button. The right column is hidden, and the main column has the menu of the page |
| 320 px, the page of the parts | The same bar. The part list opens with the 4 parts. The page has no sideways scroll |
| The 35 document pages at 320 px and at 1280 px | Each page has 1 `h1`, a link back, the source link and no link to a previous or next page. No script failed, and no page has a sideways scroll |
| The 62 commands | A press of each InlineCommand calls `writeText` 1 time with the exact text of its command. The state goes to `done`, and it goes back after 1.5 s |
| The 9 code blocks | A press of each CopyButton calls `writeText` with the text of its `pre` |

- The check of the commands replaced `Clipboard.prototype.writeText` with a function that records each call. So it proves the path from the press to the browser function, and the text.
- The write to the real clipboard is not proven. The browser of the check refuses it with "Document is not focused", and the InlineCommand then shows its error text.
- The look at the document pages found 1 fault of `layout.md`. The foot stopped above the bottom padding of the left column, so a long list showed under it. Row R-4 of `mistakes.md` has it, and the reference has the 3 lines that correct it.
- When a script of the kit does not load, the Popover of the bar stays hidden, so the bar has no part list. A test server that reset connections showed this.

## Before version 0.1.0: the skill astro-docs of astro-kit 1.0.2

Model: `claude-sonnet-5-6`, on 2026-12-29, 1 run of each case, with the facts of version 1.0.0. The runs cost 5.06 USD. 1 run shows that a case works. It does not measure the skill.

| Case then | Case now | What it asks | Score |
|---|---|---|---|
| `astro-docs-trigger` | `live-docs-trigger` | A docs site starts the skill | 1.00 |
| `astro-docs-no-trigger` | `live-docs-no-trigger` | A page with a privacy text does not start it | 1.00 |
| `astro-docs-behaviour` | `live-docs-behaviour` | 2 parts that read their data from files | 1.00 |
| `astro-docs-gap` | `live-docs-gap` | The site says that the project has no API | 1.00 |
| `astro-docs-check` | `live-docs-check-faults` | The report names 7 planted faults | 11 of 11 checks, no judge |

- `astro-docs-old-version` ran with `astro-kit` 1.0.3 and got 1.00. It is `live-docs-old-version` now.
- A site that the old skill made passed its checks, and the owner still found 8 faults of the idea on it. So these scores do not prove the idea of a site.
