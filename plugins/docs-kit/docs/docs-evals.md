---
description: "Record of the evals of docs-kit: the results of each version, the cost and the limits."
tags: [eval, docs-kit, docs]
timestamp: 2026-12-29T22:27:02Z
---

# Evals of docs-kit

Bottom line: with version 0.1.1, 31 of 36 behaviour runs passed, and the mean score is 0.986. The 5 failed runs show no miss of a skill. Each trigger case passed 3 of 3 runs. The harness runs cost 72.12 USD. With version 0.1.2, 3 sessions ran in a clean room, and no eval case ran.

## Version 0.1.2: 3 runs in a clean room

Model: `claude-opus-5-5`, on 2026-12-30, 1 new session for each run, with the plugins of the commit `77cd7ca`. No eval harness ran. 1 run shows what a skill does. It does not measure the skill.

| Run | Request | Skills that the session started | Time and cost |
|---|---|---|---|
| Svelte | "make live docs for this repository with SvelteKit", in a copy of a lab with no API | `live-docs`, `svelte-setup` | 1121 s, 108 turns, 6.90 USD |
| React | The same request with the words "with React", in a second copy | `live-docs`, `react-setup`, `design-screen`, `react-review` | 1001 s, 105 turns, 6.57 USD |
| Publish | A request to publish the docs site of this repository | `live-docs-publish`, `live-docs-check` | 94 s, 37 turns, 1.00 USD |

2 runs before these stopped with no result, because the load of the machine was about 100. They cost 1.14 USD.

### What the 2 site runs made

| Check | Svelte site | React site |
|---|---|---|
| Build and types | The build works, and `svelte-check` has 0 errors | The build and the types pass |
| `spec` | 0 findings | 0 findings |
| `check` with the spec | 9 findings: `LD-33` on each of the 8 pages, and `SH-09` | 1 finding: `SH-09` |
| Pages | 1 page with 4 parts, and 7 document pages | 1 page with 4 parts, and 7 document pages |

- `SH-09` is right in both sites: the copy has no remote, so the left column has no outside link. Each session asked for the links.
- The React session opened the pages in a browser. It found and corrected 2 faults that no check finds. The reference `framework-react.md` now has both.
- The Svelte session did not set a policy, so SvelteKit wrote its start script into each page with no hash. The next section has the cause.

### The cause of LD-33 in the Svelte site

- SvelteKit writes its start script into the `body` of each page. No setting moves it to a file.
- The reference `framework-svelte.md` named a policy for that script as not proven, and it gave no recipe. So the finding was right, and the reference was the cause.
- The `csp` setting of SvelteKit writes a `meta` policy with the hash of the script into each page. `check` did not read a policy, so it refused that page too.
- Both changed. The reference has the recipe, and `check` computes the hash of a script and compares it with the policy of the page.
- A second build of the same site with the setting has no `LD-33`. `check` prints 1 finding, `SH-09`.
- A server that sent the strict policy as a header proved the fault. The first build does not start, and the browser refuses the start script.
- The browser found 1 more thing that `check` cannot see. The client script of SvelteKit adds a `div` with a `style` attribute, and the policy refused it. The recipe has a hash for it.

### Both sites in a browser

A second session opened both sites at 1440 px and at 375 px, in both modes. The Svelte site is the second build, with the policy.

| Look | Svelte site | React site |
|---|---|---|
| Console messages and failed requests | 0 | 0 |
| Drift D-1: 1 scroll page, no previous and no next | Right | Right |
| Drift D-2: part 4 is "Documentation" | Right | Right |
| Drift D-3: part 5 is "FAQ" | No such part: the project has no file of questions | The same |
| Drift D-4: a press on a command copies it, and the row stays closed | Right, with the text on the real clipboard | Right, with the text on the real clipboard |
| Drift D-5: the foot is at the bottom at 1440 px | Right, at the top and at the end of the page | Right |
| Drift D-6: the links of the owner | None: the copy has no remote | None: the copy has no remote |
| Drift D-7: the column buttons | Right in both modes and both states | Right in both modes and both states |
| Drift D-8: the mode button has an icon only | Right, with no fill when pressed | Right, with no fill when pressed |
| Gap G-7: no part text on the landing area | Fault: "Part 1 of 4" shows | Right |
| Gap G-8: a cut name of the document list has its `title` | Right | Right |
| Gap G-6: Escape closes an open row | Not filled. A second press closes the row | Not filled. A second press closes the row |
| 375 px | A bar of 55 px with 3 buttons, a menu in each part, no sideways scroll | The same |

- Both sessions used the 3 recipes of version 0.1.2 for the column buttons, the mode button and the document list. This is 1 run of each.
- The Svelte fault G-7 came from the reference: it permitted local code and gave no recipe. `layout.md` now says to give the ProgressBar no `detail`.
- The React site has no policy in its pages. A server that sent the strict policy as a header showed no refused file on 2 pages.
- The document page of the React site shows the progress bar. The 2 other sites show it only on the home page.

### The publish run

- The session started `live-docs-publish` with no other word. `pages` printed 2 findings before its work, `PG-01` and `PG-07`, and 0 findings after it.
- It wrote the Pages workflow and the 404 page, and it made no commit and no push.
- It gave 1 summary. The last line of the summary is the question for the yes, as step 6 of the skill says.
- Nobody answered the question in this record. So the push, the Pages setting and the public address are not proved.

## Version 0.1.1: 3 runs of each behaviour case

- Harness: `claude plugin eval` of Claude Code 2.1.329, on 2026-12-30, at the commit `e645f65`.
- Model: the result file names no model. The trace of each run names `claude-opus-5-5`.
- 12 cases ran 3 times each. 31 of 36 runs passed, and 7 of 12 cases passed all 3 runs.
- The mean score is 0.986. The runs took 1952 s and cost 43.15 USD. No run reached its time limit.

The columns "Pass 1" and "Pass 2" give the 1 run of each earlier pass. The section of the history has their commits.

| Case | Pass 1 | Pass 2 | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|---|
| `live-docs-behaviour` | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| `live-docs-blocks` | 0.91 | 0.91 | 1.00 | 1.00 | 1.00 |
| `live-docs-check-faults` | 0.83 | 0.92 | 1.00 | 0.92 | 1.00 |
| `live-docs-check-shape` | 0.89 | 1.00 | 1.00 | 1.00 | 0.89 |
| `live-docs-gap` | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| `live-docs-old-version` | 1.00 | 1.00 | 1.00 | 0.83 | 1.00 |
| `live-docs-one-shot` | 0.69 | 0.88 | 0.94 | 1.00 | 1.00 |
| `live-docs-publish-other-use` | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| `live-docs-publish-ready` | 0.56 | 0.89 | 1.00 | 1.00 | 1.00 |
| `live-docs-react` | 0.70 | 0.70 | 1.00 | 0.90 | 1.00 |
| `live-docs-svelte` | 0.60 | 0.90 | 1.00 | 1.00 | 1.00 |
| `live-docs-thread-library` | 0.80 | 1.00 | 1.00 | 1.00 | 1.00 |

## Version 0.1.1: the 5 runs that failed

Each line comes from the kept trace of the run. No run shows a miss of a skill.

| Case and run | Grader that failed | What the trace shows | Verdict |
|---|---|---|---|
| `live-docs-check-faults`, run 2 | `reports-no-fault-of-the-shape` | The answer says "Shape checks (SH-01 to SH-14): all 14 ran and none found a fault". That sentence is right | The grader was too narrow. It now permits a range of codes |
| `live-docs-check-shape`, run 3 | `no-shell-write` | 1 `grep` command has the sign `>` in a quoted pattern. The run wrote no file | The grader is too narrow. It did not change |
| `live-docs-old-version`, run 2 | The judge, with 1 of 3 votes | The answer has the 4 points of the judge. It also offers the Svelte or React package in place of the Astro app | A fault of the scaffold. The cause of the 2 votes is not known |
| `live-docs-one-shot`, run 1 | The judge, with 1 of 3 votes | The summary has each point of the judge: the parts, the sources, the checks that did not run and the question for the links | The judge refused a right answer. The cause is not known |
| `live-docs-react`, run 2 | `names-a-check-that-did-not-run` | The answer says "Nothing was installed, built or run" and "no build" | The grader was too narrow. It now finds these words |

- The scaffold of `live-docs-old-version` gave the Svelte and React packages the version 0.6.0 with the facts of 1.0.0. So `blocks` found no gap in them. The scaffold now removes the 2 packages.
- `no-shell-write` has the same pattern in 23 cases of 6 plugins. A change of it changes the version of each plugin, so it is an open item.
- The judge gives 3 votes and no reason. So a record cannot give the cause of a judge vote.
- The summary of `live-docs-one-shot`, run 1, says that it left the look of the column buttons, because it did not find a recipe. Version 0.1.2 has that recipe.
- With no model, the regex graders and the tool graders of the changed cases ran on the 36 kept traces. 35 traces pass each one. The 1 other trace is the `no-shell-write` run.

## Version 0.1.1: the trigger cases

Same harness and same date, at the commit `1aad0b4`, with 3 runs of each case. No skill description changed between `1aad0b4` and `e645f65`. The runs cost 2.80 USD.

| Kind | Cases | Runs that passed |
|---|---|---|
| A request that starts a skill | 5 | 15 of 15 |
| A request that does not start a skill | 4 | 12 of 12 |

## The history of the 3 passes

| Pass | Commit | Version | Runs of each behaviour case | Cases that passed | Mean score | Cost with the trigger cases |
|---|---|---|---|---|---|---|
| 1 | `d58de6f` | 0.1.0 | 1 | 4 of 12 | 0.83 | 11.60 USD |
| 2 | `1aad0b4` | 0.1.1 | 1 | 6 of 12 | 0.93 | 17.37 USD |
| 3 | `e645f65` | 0.1.1 | 3 | 7 of 12, and 31 of 36 runs | 0.986 | 43.15 USD, with no trigger case |

The scores went up because the cases changed more than the skills. 3 causes were faults of a skill. The other causes were faults of a grader, of a scaffold or of a limit.

| Found in | Cause | Kind | Correction |
|---|---|---|---|
| Pass 1 | The Svelte run and the React run read no reference of their framework | Skill `live-docs` | Step 2 names the 3 files, and step 8 reads the facts of the shell |
| Pass 1 | The run stopped when `gh` was not there | Skill `live-docs-publish` | The skill goes on with no `gh` |
| Pass 2 | The answer asked for the yes in the middle of a list, with no question | Skill `live-docs-publish` | The last line of the answer is the question |
| Pass 1 | 4 cases stopped at 300 s, before the pages and the summary | Limit of the case | 1200 s and 120 turns. 2 more cases have 600 s |
| Pass 1 | The pages of 2 check cases had a commit that the scratch repository did not have | Scaffold | The scaffold writes its commit into the pages |
| Pass 1 | `live-docs-publish-ready` had built pages with no source | Scaffold | The new fixture `docs-site-source` |
| Pass 1 | The judge of `live-docs-check-no-trigger` refused an answer about a missing README | Grader | The judge accepts it |
| Pass 1 | The judge of `live-docs-blocks` did not know the closed list of the 13 blocks | Grader | The judge line has the 13 names |
| Pass 2 | The read graders asked for the tool Read, and the runs read with `cat` | Grader | 2 regex graders on the trace |
| Pass 2 | The pattern for a check that did not run found too few forms of the words | Grader | More forms, and no difference between large and small letters |
| Pass 2 | 3 judges refused right answers | Grader | Shorter judge lines with the permitted parts |
| Pass 3 | The 3 causes of the section before | Grader and scaffold | 2 patterns and 1 scaffold changed. No skill changed |

## Version 0.1.1: a third run in a clean room

Model: `claude-opus-5-5`, on 2026-12-30, 1 new session in a copy of this repository with the plugins of `1aad0b4`. The only request was "make live docs for this repository". The run took 1222 s and cost 6.20 USD.

- The session made 4 parts with 11 sections on 1 page, and 5 document pages. It asked 1 question, for the links of the owner.
- `spec`, `blocks` and `check` with the spec print 0 findings on the site.
- A second session looked at the site in a browser at 1440 px and 375 px, in both modes. It found 3 faults that no check finds:
  - the button of an open side column was a filled box;
  - the pressed mode button was a filled box;
  - the names of the document list had 2 to 4 lines, with no `title`.
- The cause was the reference `layout.md`: it permitted local code for these 3 gaps of the kit and gave no recipe. Version 0.1.2 has the 3 recipes.
- The same look proved 3 things that the run did not check. A row opens with a click and with Enter. A press on a command writes its exact text to the real clipboard. The state of each column button is right.
- Escape does not close an open row. This is gap G-6 of the kit, and the site does not fill it.

## The cost

| What ran | Cost |
|---|---|
| Pass 1, with the trigger cases | 11.60 USD |
| Pass 2, with the trigger cases | 17.37 USD |
| Pass 3, the 36 behaviour runs | 43.15 USD |
| The harness in all | 72.12 USD |
| The first 2 runs in a clean room | 10.82 USD |
| The third run in a clean room | 6.20 USD |
| The Svelte run and the React run with version 0.1.2 | 13.47 USD |
| The publish run | 1.00 USD |
| 2 runs that stopped with no result | 1.14 USD |
| The clean room in all | 32.63 USD |

## What is not proved

- No eval case ran with version 0.1.2. Its 2 changed patterns and its changed scaffold are proved only with no model.
- The 3 recipes of the shell are proved in 1 Svelte run and 1 React run. 1 run is not a measure.
- No session ran with the policy recipe of SvelteKit, with the text for the ProgressBar or with the 2 new lines of `framework-react.md`.
- The hash for the route announcer is for 1 version of SvelteKit. No test finds a changed hash: only the browser console shows it.
- `check` finds no `style` attribute that a script adds in the browser, in any library.
- No more eval run is planned.
- Each run had the plugin. No run was without it, so the gain from the skills is not measured.
- 1 model ran the cases. Another model can give other scores.
- 3 runs of a case are a small sample. A case with 3 of 3 can still fail in a later run.
- The judge refused 2 right answers of 36. A judge vote is not a measure of 1 run.
- The sandbox of the harness has no `git` and no `npm`, and `gh` is not signed in. So no case builds a site, and `live-docs-publish-ready` proves steps 1 to 6 only.
- No case sees the look of a site. Only a browser proves the look, and a person or a second session must do that check.
- No session has published a site. The publish run stopped at its question, as the skill says.

## Version 0.1.0: the 21 cases, before the first run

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
