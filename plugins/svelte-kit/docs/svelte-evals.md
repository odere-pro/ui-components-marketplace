---
description: "The evals of svelte-kit: what each case measures, the results of the first run, the corrected cases, the cost and the limits."
tags: [eval, svelte-kit, docs]
timestamp: 2026-12-25T13:30:00Z
---

# Evals of svelte-kit

Bottom line: the skills do their work. Each of the 17 trigger cases and near cases scored 1.00, and the lowest mean of the 18 other cases is 0.88. Most lost points came from checks that refused a right answer. No run without the plugin exists, so the gain is not measured.

## Version 1.0.1: the changed and the new cases

Model: `claude-sonnet-5-6`, on 2026-12-29, 1 run of each case, with the facts of version 1.0.0. The limit was 5 USD, and the runs cost 3.66 USD. 1 run shows that a case works. It does not measure the skill.

| Case | What is new | Score |
|---|---|---|
| `svelte-upgrade-removed` | New: the 4 old props of the ModeSwitch | 1.00 |
| `svelte-compose-document` | New: a document page | 1.00 |
| `svelte-setup-behaviour` | It asks for the `label` of the ModeSwitch | 1.00 |
| `svelte-debug-options` | It accepts a Button with `submit` | 1.00 |
| `svelte-review-controls` | The judge accepts a Button with `submit` | 1.00 |
| `svelte-test-behaviour` | It finds the switch by its label | 0.88 |

In `svelte-test-behaviour` only the judge refused. The answer does not say that the test finds the page by role and name. The test file does so, and a check of the file proves it.

## Version 0.6.2: which component the skills pick

Model: `claude-sonnet-5-6`, on 2026-12-29, with the facts of version 1.0.0 before its release. The 170 needs of `cases.json` ran 2 times: before and after the change of `svelte-build`. 1 run answers 10 needs, and it cannot read `cases.json`.

| Skill | Before | After |
|---|---|---|
| `svelte-build` | 159 of 160 | 159 of 160 |
| `svelte-compose` | 10 of 10 | 10 of 10 |
| Both | 169 of 170 (99.4%) | 169 of 170 (99.4%) |

The change has no measured gain. In the 3 library plugins together, 505 of 510 picks were right before and 506 of 510 after. That difference is noise.

| Need | Picked before | Picked after | Right |
|---|---|---|---|
| 140 | AgentState | AgentState | TaskCard |

- Need 140 is about jobs of assistants. The facts of the TaskCard ask for a branch and a diff, and the need has none. The text of the facts is the cause, not the skill.
- The change has 2 parts. The skill now sends the model to the tables "Choose by need" of the index. It also says to pick the component that makes a place before the parts in it.
- Version 1.0.0 has a new text for need 140 and for the TaskCard. These results are for the old text.
- The needs and the facts have the same author, so the rate of real requests can be lower.
- The 34 runs of this plugin cost 14.67 USD at list price. `make picks PLUGIN=svelte-kit` runs the needs again. Ask the owner first.

## The cases

| Kind | Cases | What they measure |
|---|---|---|
| Trigger | 9: 1 for each skill, and a second one for `svelte-debug` in plain words | The model starts the skill for the request |
| Near case | 8: 1 for each skill | The model does not start the skill for a request about Svelte or the web alone |
| Behaviour | 15, in `evals/` | The skill does its work in a small app |
| Joined | 3, in `tests/evals/` of the repo | The skill also calls a skill of `design-principles` or `storybook-kit` |

The behaviour cases are the counterpart of the cases of the Astro plugin. 3 of them measure what is different in Svelte:

| Case | Fault or need |
|---|---|
| `svelte-build-content` | Content for the actions of a Card and an event of a Dialog. The old forms show no error |
| `svelte-debug-event` | An `on:confirm` that never runs, in a page with a green build |
| `svelte-debug-behaviour` | A form that keeps the values of the last record in the route `/orders/[id]` |

## Results of version 0.1.0

Model: `claude-sonnet-5-6`, on 2026-12-25. Each case ran 1 time. The 5 cases that lost a point ran 2 more times. The scores are from before the correction of the cases below.

| Kind | Cases | Score 1.00 |
|---|---|---|
| Trigger | 9 | 9 |
| Near case | 8 | 8 |
| Behaviour | 15 | 12 |
| Joined | 3 | 1 |

The other 5 cases each lost 1 check in a run, and 1 run lost 2:

| Case | Mean of 3 runs | Lost check |
|---|---|---|
| `svelte-compose-behaviour` | 0.88 (0.82 to 0.91) | `reads-the-data` in 3 runs, the judge in 1 run |
| `svelte-compose-plan` | 0.90 | `reads-the-data` in 3 runs |
| `svelte-review-design` | 0.91 (0.86 to 1.00) | `reports-the-place` in 2 runs |
| `svelte-review-behaviour` | 0.93 (0.90 to 1.00) | `reports-the-result` in 2 runs |
| `svelte-debug-behaviour` | 0.95 (0.86 to 1.00) | The judge in 1 run |

All runs cost 18.56 USD at list price.

### Corrected cases

A person did not grade the runs. An agent read the 10 saved answers of the second and the third run.

| Case | Fault of the case | Correction |
|---|---|---|
| `svelte-compose-behaviour`, `svelte-compose-plan` | The check wanted `orders.json` in `+page.svelte`. A `load` function in `+page.ts` is also right, and the layout needs it for the title | The check accepts each page or load file that the model writes |
| `svelte-review-behaviour`, `svelte-review-design` | The check wanted the file name at each line. The answer gave a short name one time, and then wrote `P:27` or `page:27` | The check accepts the short names `P`, `Page` and `page` |

The corrected checks pass on the 8 saved answers of these 4 cases. They fail on the same answers without the data file or without the line numbers. No case ran again with a model after the correction.

The judge is not changed. It refused 1 answer of `svelte-compose-behaviour` that has each point of its text. Its refused answer of `svelte-debug-behaviour` is not saved, so the cause is not known.

## Version 0.5.1: the corrected upgrade case

Model: `claude-sonnet-5-6`, on 2026-12-27. `svelte-upgrade-behaviour` ran 3 times and scored 1.00 in each run. The cost was 1.16 USD at list price.

- Before the correction, 3 checks wanted the versions of an older test app. No answer passed them after the app changed.
- No other case ran with this version, and no run without the plugin was made.

## Version 0.6.0: the form with `submit`

Model: `claude-sonnet-5-6`, on 2026-12-28, with the facts of version 0.6.0 from npm. The 2 cases that changed for this version ran 2 times each. The cost was 2.98 USD at list price.

| Case | Scores | Lost check |
|---|---|---|
| `svelte-build-behaviour` | 1.00 and 1.00 | None |
| `svelte-build-settings` | 1.00 and 1.00 | None |

The owner agreed to a cost of about 9.40 USD for the 3 library plugins. The 12 runs cost 8.34 USD, so a third run of each case was not made. No other case ran with this version.

## Run them

1. Ask the owner.
2. Run `make evals PLUGIN=svelte-kit TAG=trigger`, and then `TAG=no-trigger`.
3. Run `make evals PLUGIN=svelte-kit TAG=behaviour SCAFFOLD=1`.
4. Run `make evals PLUGIN=joined SCAFFOLD=1 CASE='svelte-*'`.
5. To read the answers later, add `--keep-temp` to the command of `make evals`. Without it, the command deletes the traces.
6. Write the results here, with the model, the date, the number of runs and the cost.

## Limits

- The app of the cases has no installed Svelte, so no run can build a page.
- 13 of the 18 behaviour and joined cases ran only 1 time. 1 run is a small sample.
- A low score can come from a fault of a case. Read each saved answer before you change a skill.
