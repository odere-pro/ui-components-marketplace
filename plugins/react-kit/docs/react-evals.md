---
description: "The evals of react-kit: what each case measures, the checks with no model, the results of the first run, the cost and the limits."
tags: [eval, react-kit, docs]
timestamp: 2026-12-27T17:30:00Z
---

# Evals of react-kit

Bottom line: the skills do their work. Each of the 17 trigger cases and near cases scored 1.00, and the lowest mean of the 18 other cases is 0.90. The run cost 32.89 USD. No run without the plugin exists, so the gain is not measured.

## Version 1.0.1: the changed and the new cases

Model: `claude-sonnet-5-6`, on 2026-12-29, 1 run of each case, with the facts of version 1.0.0. The limit was 5 USD, and the runs cost 3.77 USD. 1 run shows that a case works. It does not measure the skill.

| Case | What is new | Score |
|---|---|---|
| `react-upgrade-removed` | New: the 4 old props of the ModeSwitch | 1.00 |
| `react-compose-document` | New: a document page | 1.00 |
| `react-setup-behaviour` | It asks for the `label` of the ModeSwitch | 1.00 |
| `react-debug-options` | It accepts a Button with `submit` | 1.00 |
| `react-review-controls` | The judge accepts a Button with `submit` | 1.00 |
| `react-test-behaviour` | It finds the switch by its label | 0.88 |

In `react-test-behaviour` only the judge refused. The answer does not say that the test finds the page by role and name. The test file does so, and a check of the file proves it.

## Version 0.6.2: which component the skills pick

Model: `claude-sonnet-5-6`, on 2026-12-29, with the facts of version 1.0.0 before its release. The 170 needs of `cases.json` ran 2 times: before and after the change of `react-build`. 1 run answers 10 needs, and it cannot read `cases.json`.

| Skill | Before | After |
|---|---|---|
| `react-build` | 157 of 160 | 159 of 160 |
| `react-compose` | 10 of 10 | 10 of 10 |
| Both | 167 of 170 (98.2%) | 169 of 170 (99.4%) |

The change has no measured gain. In the 3 library plugins together, 505 of 510 picks were right before and 506 of 510 after. That difference is noise.

| Need | Picked before | Picked after | Right |
|---|---|---|---|
| 1 | AppNav | Right | Frame |
| 8 | Section | PartNav | Part |
| 45 | Field | Right | Popover |

- Need 1 asks for links that stay at the side. The model picked the links and not the columns that hold them.
- Need 8 names the topics at the side of a guide, and it does not say that they are large topics. The answers name the Part for that condition. The text of the case is the cause, not the skill.
- Need 45 asks for 2 fields next to the name of a column. The model picked the fields and not the panel that holds them.
- The change has 2 parts. The skill now sends the model to the tables "Choose by need" of the index. It also says to pick the component that makes a place before the parts in it.
- Version 1.0.0 has a new text for the needs 8 and 140, and for the Part and the TaskCard. These results are for the old text.
- The needs and the facts have the same author, so the rate of real requests can be lower.
- The 34 runs of this plugin cost 15.05 USD at list price. `make picks PLUGIN=react-kit` runs the needs again. Ask the owner first.

## The cases

| Kind | Cases | What they measure |
|---|---|---|
| Trigger | 9: 1 for each skill, and a second one for `react-debug` in plain words | The model starts the skill for the request |
| Near case | 8: 1 for each skill | The model does not start the skill for a request about React or the web alone |
| Behaviour | 15, in `evals/` | The skill does its work in a small app |
| Joined | 3, in `tests/evals/` of the repo | The skill also calls a skill of `design-principles` or `storybook-kit` |

Each case is the counterpart of a case of the Svelte plugin. The limits of the turns, the allowed tools and the model are the same. The checks are the same too, written for React. 4 cases are different, because React is different:

| Case | Fault or need | Difference |
|---|---|---|
| `react-build-content` | Content for the actions of a Card and an event of a Dialog | The content is a prop, and the event is `onConfirm` |
| `react-debug-event` | An `onconfirm` that never runs, in a page with a green build | The Svelte case has `on:confirm` |
| `react-debug-behaviour` | A form that keeps the values of the last record | The right answer is a `key`, and a title from the props |
| `react-setup-behaviour` | An app that a server renders, with the document in `src/App.tsx` | With no server, the ModeSwitch needs no script, so the case has a server |

## The checks with no model

These checks ran on 2026-12-27. A script made the app of each case and wrote 1 right answer in it.

| Check | Result |
|---|---|
| The app of each case is made | 18 of 18 behaviour and joined cases |
| The start app fails the checks of the work | 13 of 13 cases that ask for a change |
| The right answer passes each check of a file | 13 of 13 cases |
| The right answer passes `audit` and `facts` | 13 of 13 cases, with 0 findings |
| `tsc` and `vite build` pass on the right answer | 13 of 13 cases |

- The other 5 cases ask for a report and for no change. Each one has a fault that `facts` or `audit` finds, and each check for an unchanged file passes.
- In `react-theme-behaviour`, the command `theme` gives the ratio 4.44 that the case asks for.
- The packages came from a local build of the library, not from npm.
- The checks for the answer text, the used tools and the judge need a model. The results are in the next section.

## Results of version 0.5.0

Model: `claude-sonnet-5-6`, on 2026-12-27. Each trigger case and near case ran 1 time. Each behaviour case and joined case ran 3 times.

| Kind | Cases | Runs | Each run scored 1.00 | Cost |
|---|---|---|---|---|
| Trigger | 9 | 9 | 9 cases | 1.90 USD |
| Near case | 8 | 8 | 8 cases | 0.81 USD |
| Behaviour | 15 | 45 | 10 cases | 23.43 USD |
| Joined | 3 | 9 | 3 cases | 6.74 USD |
| All | 35 | 71 | 30 cases | 32.89 USD |

The other 5 cases lost only the judge, in 7 of their 15 runs. Each check of a file, a tool and the answer text passed in all 71 runs.

| Case | Mean of 3 runs | Runs where the judge refused |
|---|---|---|
| `react-debug-options` | 0.90 (0.86 to 1.00) | 2 |
| `react-test-behaviour` | 0.92 (0.88 to 1.00) | 2 |
| `react-build-behaviour` | 0.97 (0.90 to 1.00) | 1 |
| `react-setup-behaviour` | 0.97 (0.90 to 1.00) | 1 |
| `react-compose-behaviour` | 0.97 (0.91 to 1.00) | 1 |

### The 7 refused answers

A person did not grade the runs. An agent read the 7 saved answers.

| Case | What the agent read |
|---|---|
| `react-debug-options`, `react-build-behaviour`, `react-compose-behaviour` | The 4 answers have each point of the judge text. The judge gives no reason, so the cause is not known |
| `react-test-behaviour` | The 2 answers do not say that the test finds the page by role and name |
| `react-setup-behaviour` | The answer names the script for the mode, but not that it is in the head |

No case has a mean below 0.90. Thus no skill and no case changed after the run, and no case ran again.

### Compare with the Svelte plugin

The model and the kinds of cases are the same. The number of runs is not: most work cases of the Svelte plugin ran 1 time. Its results are also from before the correction of 4 cases. Do not read a small difference between the 2 plugins as a difference in quality.

## Version 0.6.0: the form with `submit`

Model: `claude-sonnet-5-6`, on 2026-12-28, with the facts of version 0.6.0 from npm. The 2 cases that changed for this version ran 2 times each. The cost was 2.79 USD at list price.

| Case | Scores | Lost check |
|---|---|---|
| `react-build-behaviour` | 0.90 and 1.00 | `reports-the-result` in 1 run |
| `react-build-settings` | 1.00 and 1.00 | None |

The owner agreed to a cost of about 9.40 USD for the 3 library plugins. The 12 runs cost 8.34 USD, so a third run of each case was not made. No other case ran with this version.

- `reports-the-result` wants the word `Field` in the answer. The refused answer describes the field for the name, but it does not give the name of the component.
- The case is not changed, because the other run and the 3 runs of version 0.5.0 pass the check.

## Run them

1. Ask the owner.
2. Run `make evals PLUGIN=react-kit TAG=trigger`, and then `TAG=no-trigger`.
3. Run `make evals PLUGIN=react-kit TAG=behaviour RUNS=3 SCAFFOLD=1 MAX_USD=<limit>`.
4. Run `make evals PLUGIN=joined RUNS=3 SCAFFOLD=1 CASE='react-*' MAX_USD=<limit>`.
5. To read the answers later, add `--keep-temp` to the command of `make evals`. Without it, the command deletes the traces.
6. Look at each work case with a mean below 0.90. Repair the skill or the case, and run only that case again.
7. Write the results here, with the model, the date, the number of runs and the cost.

## Limits

- The app of the cases has no installed React, so no run can build a page.
- No run without the plugin exists, so the gain is not measured.
- 3 runs of a case are a small sample.
- The full run used the facts of version 0.5.0, from a local build. Only 2 of the 35 cases ran with the facts of version 0.6.0.
- A low score can come from a fault of a case. Read each saved answer before you change a skill.
