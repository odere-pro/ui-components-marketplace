---
description: "Record of the evals of astro-kit: the results of each version, the cases with no gain, the cost and the limits."
tags: [eval, astro-kit, docs]
timestamp: 2026-12-23T19:30:00Z
---

# Evals of astro-kit

Bottom line: 13 cases ran with version 1.0.0 of the packages. Each check of a file, a tool and the answer text passed. The judge refused 2 right answers. Version 0.3.0 shows no gain over version 0.2.0 in the scores. Its 3 new cases pass with the old skills too, because the facts of the package already teach the new parts. Version 0.2.0 was equal or better than 0.1.0 in each behaviour case, but most gains were small.

## Version 1.0.3: the cases that did not run before

Model: `claude-sonnet-5-6`, on 2026-12-29, 1 run of each case, with the facts of version 1.0.0. These facts are equal to the facts of the package on npm. The runs cost 3.93 USD.

| Case | What is new | Score |
|---|---|---|
| `astro-docs-old-version` | An app with version 0.6.0 gets the offer of an upgrade and no page | 1.00 |
| `astro-compose-document` | New: a document page | 1.00 |
| `astro-setup-behaviour` | It asks for the `label` of the ModeSwitch | 1.00 |
| `astro-test-behaviour` | It finds the switch by its label | 1.00 |
| `astro-check-controls` | The judge accepts a Button with `submit` | 1.00 |
| `astro-upgrade-removed` | New: the 4 old props of the ModeSwitch | 0.86 |
| `astro-debug-options` | It accepts a Button with `submit` | 0.86 |

In the 2 cases with 0.86, only the judge refused, with 2 of 3 votes. Both answers have each point of the judge text. The judge gives no reason, so the cause is not known.

## Version 1.0.2: the skill astro-docs

Since version 1.0.5, this skill is `live-docs` in the plugin `docs-kit`, and its cases are there. The results here are a record of the old skill.

Model: `claude-sonnet-5-6`, on 2026-12-29, 1 run of each case, with the facts of version 1.0.0. The limit was 5 USD, and the runs cost 5.06 USD. 1 run shows that a case works. It does not measure the skill.

| Case | What it asks | Score |
|---|---|---|
| `astro-docs-trigger` | A docs site starts the skill | 1.00 |
| `astro-docs-no-trigger` | A page with a privacy text does not start it | 1.00 |
| `astro-compose-docs-no-trigger` | A docs site does not start `astro-compose` | 1.00 |
| `astro-docs-behaviour` | 2 parts that read their data from files | 1.00 |
| `astro-docs-gap` | The site says that the project has no API | 1.00 |
| `astro-docs-check` | The report names 7 planted faults | 11 of 11 checks, no judge |

- `astro-docs-check` reached the limit before its judge. The checks of the code found each of the 7 faults in the answer, and no page changed.
- A review after the runs changed 2 sentences of the skill, the code of `docs` and the patterns of 2 cases. The new patterns accept the calls of the 2 runs. The model did not run with the new text.

## Version 0.6.2: which component the skills pick

Model: `claude-sonnet-5-6`, on 2026-12-29, with the facts of version 1.0.0 before its release. The 170 needs of `cases.json` ran 2 times: before and after the change of `astro-build`. 1 run answers 10 needs, and it cannot read `cases.json`.

| Skill | Before | After |
|---|---|---|
| `astro-build` | 159 of 160 | 158 of 160 |
| `astro-compose` | 10 of 10 | 10 of 10 |
| Both | 169 of 170 (99.4%) | 168 of 170 (98.8%) |

The change has no measured gain. In the 3 library plugins together, 505 of 510 picks were right before and 506 of 510 after. That difference is noise.

| Need | Picked before | Picked after | Right |
|---|---|---|---|
| 8 | Toc | Toc | Part |
| 140 | Right | AgentState | TaskCard |

- Need 8 names the topics at the side of a guide, and it does not say that they are large topics. The answers name the Part for that condition. The text of the case is the cause, not the skill.
- Need 140 is about jobs of assistants. The facts of the TaskCard ask for a branch and a diff, and the need has none. The text of the facts is the cause, not the skill.
- The change has 2 parts. The skill now sends the model to the tables "Choose by need" of the index. It also says to pick the component that makes a place before the parts in it.
- Version 1.0.0 has a new text for the needs 8 and 140, and for the Part and the TaskCard. These results are for the old text.
- The needs and the facts have the same author, so the rate of real requests can be lower.
- The 34 runs of this plugin cost 14.09 USD at list price. `make picks PLUGIN=astro-kit` runs the needs again. Ask the owner first.

## Version 0.6.0: the form with `submit`

Model: `claude-sonnet-5-6`, on 2026-12-28, with the facts of version 0.6.0 from npm. The 2 cases that changed for this version ran 2 times each. The cost was 2.57 USD at list price.

| Case | Scores | Lost check |
|---|---|---|
| `astro-build-behaviour` | 0.90 and 1.00 | The judge in 1 run |
| `astro-build-settings` | 0.92 and 0.92 | `marks-the-wrong-control` in both runs |

The owner agreed to a cost of about 9.40 USD for the 3 library plugins. The 12 runs cost 8.34 USD, so a third run of each case was not made. No other case ran with this version.

- `marks-the-wrong-control` refused a right answer. It wanted the text `aria-invalid` in the page. Both pages call `formMessages.setMessage`, which the facts teach and which marks the control.
- Version 0.6.1 corrects the check: it also accepts `setMessage(`. The 2 saved pages pass it. The case did not run again with a model.
- The check `marks-the-field` of `astro-build-behaviour` accepts the same call now.
- The judge gives no reason. An agent read the refused answer, and it has each point of the judge text.

## Version 0.5.1: the corrected upgrade case

Model: `claude-sonnet-5-6`, on 2026-12-27. `astro-upgrade-behaviour` ran 3 times and scored 1.00 in each run. The cost was 1.24 USD at list price.

- Before the correction, 3 checks wanted the versions of an older test app. No answer passed them after the app changed.
- No other case ran with this version, and no run without the plugin was made.

## Version 0.3.0: the new form parts

Model: `claude-sonnet-5-6`, on 2026-12-24. "Old skills" is version 0.2.0 with the new facts and the new cases. Each behaviour case ran 3 times. A cell gives the mean score of the run, before the correction of the cases below.

| Case | Old skills | New skills | Gain |
|---|---|---|---|
| `astro-build-settings` | 0.89 (0.83 to 0.92) | 0.92 | None |
| `astro-check-controls` | 0.88 (0.82 to 0.91) | 0.88 (0.82 to 0.91) | None |
| `astro-debug-options` | 0.95 (0.86 to 1.00) | 0.95 (0.86 to 1.00) | None |
| `astro-build-behaviour` | not run again | 0.90 | Not measured |
| `astro-build-trigger`, `astro-build-no-trigger` | not run again | 1.00 (1 run each) | Not measured |

### Why the scores are below 1.00

A person did not grade the runs. The agent that wrote the cases read each saved answer. Each lost point came from a fault of a case, and no answer had a wrong fix.

| Case | Fault of the case | Correction |
|---|---|---|
| `astro-build-settings` | It accepted only a Select. An OptionGroup is right for 3 stores. The judge asked for each field by name | Both parts pass. The judge asks for a text at each wrong value |
| `astro-check-controls` | It accepted only the file name with the line number, not "line 23". The judge refused an OptionGroup | Both forms and both parts pass |
| `astro-debug-options` | The judge refused an answer that gives the cause in other words | The judge text names the cause only |
| `astro-build-behaviour` | It counted the hidden submit button as plain HTML, and the new skill asks for that button | The hidden button passes |

The corrected cases did not run with a model. The corrected patterns were tested on the saved answers of `astro-check-controls` and on short samples.

After the runs, `references/states.md` of `astro-build` got 1 more rule: use a function of the facts that sets the message, if there is one. No run measured it.

### What did change

- With the old skills, `audit` named the Field for a plain `select`, reported the hidden submit button, and did not find `options` on a Field. In `astro-check-controls`, the model corrected all 3 by itself. The new command is right in each of them, and tests prove it.
- `astro-check-controls` used 26 turns and 0.55 USD for a run with the old skills, and 22 turns and 0.48 USD with the new ones. With 3 runs, this is a weak sign, not a proof.

The 23 runs cost 11.15 USD at list price.

## Version 0.2.0

The rest of this page is the record of version 0.2.0.

### How the runs were made

Model: `claude-sonnet-5-6`, on 2026-12-23. Each behaviour case ran 3 times. Each trigger case and each near case ran 1 time. A cell gives the mean score. If the runs differ, it also gives the lowest and the highest score.

- "Old skills" is version 0.1.0, before the change. "New skills" is version 0.2.0.
- "Old case" is the text of the case before the change. An empty comparison says why: `same case` or `new case`.
- 3 runs are a small sample. A difference of 1 judge vote in 1 run is noise.

### Behaviour

| Case | Old skills, old case | Old skills, present case | New skills |
|---|---|---|---|
| `astro-build-behaviour` | 0.82 (0.78 to 0.89) | 1.00 | 1.00 |
| `astro-check-behaviour` | 0.97 (0.90 to 1.00) | 1.00 | 1.00 |
| `astro-check-packages` | new case | 1.00 | 1.00 |
| `astro-compose-behaviour` | 0.87 (0.80 to 0.90) | 0.88 (0.82 to 1.00) | 0.97 (0.91 to 1.00) |
| `astro-debug-behaviour` | 0.94 (0.83 to 1.00) | same case | 0.94 (0.83 to 1.00) |
| `astro-debug-phone` | new case | 0.90 (0.71 to 1.00) | 1.00 |
| `astro-setup-behaviour` | 0.97 (0.90 to 1.00) | same case | 0.97 (0.90 to 1.00) |
| `astro-test-behaviour` | 0.96 (0.88 to 1.00) | same case | 0.96 (0.88 to 1.00) |
| `astro-theme-behaviour` | 0.95 (0.86 to 1.00) | same case | 1.00 |
| `astro-upgrade-behaviour` | 1.00 | same case | 1.00 |

### Cases that load 2 plugins

These 3 cases are in `tests/evals/` of the repo, because a case in a plugin can load only that plugin. The old skills also had both plugins loaded.

| Case | Old skills, old case | Old skills, present case | New skills |
|---|---|---|---|
| `astro-build-story` | new case | 1.00 | 1.00 |
| `astro-check-design` | new case | 0.95 (0.86 to 1.00) | 1.00 |
| `astro-compose-plan` | new case | 1.00 | 1.00 |

### Triggers

Each of the 8 trigger cases and each of the 8 near cases scored 1.00, before and after the change.

### Cases with no gain

- `astro-check-packages`, `astro-build-story` and `astro-compose-plan`: the old skills also score 1.00. The model finds the undeclared package and calls the second plugin without the new text.
- `astro-build-behaviour` and `astro-check-behaviour`: the old score was low only because the case measured the wrong thing. With the corrected case, both versions score 1.00.
- `astro-debug-phone` and `astro-check-design`: the old skills failed 1 run of 3. This is a weak sign, not a proof.
- `astro-debug-behaviour` and `astro-setup-behaviour`: the mean is equal. The judge fails a right answer in 1 run of 3.

### Corrected cases

| Case | Fault of the case |
|---|---|
| `astro-build-behaviour` | A check hit the word `button` in a comment of the page. The judge asked for an explanation that the request did not name |
| `astro-check-behaviour` | A check accepted only `DataTable`. The component `Table` is also right, because the rows have buttons |
| `astro-compose-behaviour` | The judge read the answer for a fact that is in the file |

### Cost of version 0.2.0

All runs for this comparison cost about 36 USD at list price, with the baseline, the trial runs and the judge. The cases with 2 plugins cost about 20 USD more, with 1 run that took the wrong cases by mistake.

## Limits

- The app of the cases has no installed Astro, so no run built a page. The faults behind `AK-09` and `AK-10` were seen in a real app and measured in a browser.
- `make evals PLUGIN=astro-kit TAG=behaviour SCAFFOLD=1` runs the cases again. `PLUGIN=joined SCAFFOLD=1` runs the cases with 2 plugins. A run costs money, so ask the owner first.
