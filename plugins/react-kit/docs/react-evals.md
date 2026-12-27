---
description: "The evals of react-kit: what each case measures, the checks with no model, the price of the first run and the limits."
tags: [eval, react-kit, docs]
timestamp: 2026-12-27T17:30:00Z
---

# Evals of react-kit

Bottom line: the 35 cases are ready, and no model has run them. The planned run costs 29 to 36 USD. That is more than the limit of 22 USD, so the owner decides.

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
- The checks for the answer text, the used tools and the judge need a model, so they did not run.

## The price of the first run

The plan: each trigger case and near case 1 time, and each behaviour case and joined case 3 times. The model is `claude-sonnet-5-6`, as for the Svelte plugin.

| | Trigger and near runs | Work runs | All runs | Price |
|---|---|---|---|---|
| The first run of the Svelte plugin | 17 | 28 | 45 | 18.56 USD |
| This plan | 17 | 54 | 71 | 29 to 36 USD |

- The plan has 26 more work runs, so its price is 18.56 USD plus 26 work runs.
- A work run costs 0.41 USD or more, because a trigger run is shorter. That is the mean of all 45 runs.
- A work run costs 0.66 USD or less. That is the price if the trigger runs cost nothing.

2 smaller plans:

| Plan | Runs | Price |
|---|---|---|
| Each case 1 time | 35 | 12 to 14 USD |
| Each work case 2 times | 53 | 22 to 24 USD |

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
- No run without the plugin is planned, so the gain is not measured.
- A low score can come from a fault of a case. Read each saved answer before you change a skill.
