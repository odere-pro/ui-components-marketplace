---
description: "Record of the evals of storybook-kit: the cases, the results with and without the skills, the cost and the limits."
tags: [eval, storybook-kit, docs]
timestamp: 2026-12-22T14:00:00Z
---

# Evals of storybook-kit

Bottom line: version 0.3.0 is better in the plan of the stories, and equal in most other cases. In the runs of the first version, each skill started on its request and stayed quiet on a near one. In a real Storybook, the skills gave a better result in 3 of 7 tasks and an equal result in 4. In one of these 4, an extra story had a fault. One run for each case is a small sample.

The first section below is for version 0.3.0. The sections after it are the older runs of the first version.

## Version 0.3.0, before and after

Model: `claude-sonnet-5-6`, on 2026-12-23. Each behaviour case ran 3 times. Each trigger case and each near case ran 1 time. A cell gives the mean score. If the runs differ, it also gives the lowest and the highest score.

- "Old skills" is version 0.2.0, before the change. "New skills" is version 0.3.0.
- "Old case" is the text of the case before the change. An empty comparison says why: `same case` or `new case`.
- 3 runs are a small sample. A difference of 1 judge vote in 1 run is noise.

| Case | Old skills, old case | Old skills, present case | New skills |
|---|---|---|---|
| `storybook-audit-behaviour` | 1.00 | 1.00 | 1.00 |
| `storybook-config-behaviour` | 1.00 | same case | 1.00 |
| `storybook-config-first-setup` | new case | 1.00 | 1.00 |
| `storybook-debug-behaviour` | 1.00 | same case | 0.94 (0.83 to 1.00) |
| `storybook-debug-no-tests` | new case | 1.00 | 0.95 (0.86 to 1.00) |
| `storybook-design-behaviour` | 0.93 (0.90 to 1.00) | 0.93 (0.90 to 1.00) | 1.00 |
| `storybook-design-types` | new case | 0.88 | 1.00 |
| `storybook-extend-behaviour` | 1.00 | same case | 1.00 |
| `storybook-migrate-behaviour` | 1.00 | same case | 1.00 |
| `storybook-stories-behaviour` | 0.97 (0.90 to 1.00) | same case | 1.00 |
| `storybook-test-behaviour` | 0.76 (0.57 to 0.86) | 0.95 (0.86 to 1.00) | 0.95 (0.86 to 1.00) |

Each of the 8 trigger cases and each of the 8 near cases scored 1.00, before and after the change.

The clear gain is `storybook-design-types`: the new skills ran `states` in 3 of 3 runs, and the old skills in 0 of 3. `states` could not read these types before. The answer had the right values in each run, because the model also reads the files.

These cases show no gain:

- `storybook-config-first-setup`: the old skills also score 1.00.
- `storybook-debug-no-tests`: the old skills score 1.00, and the new skills failed 1 judge vote. The model finds this fault without the new rule `QA-15`.
- `storybook-test-behaviour` and `storybook-audit-behaviour`: the scores are equal with the corrected case.
- `storybook-debug-behaviour`: it is 0.06 lower, from 1 judge vote on a right answer.
- `storybook-config-behaviour`, `storybook-extend-behaviour` and `storybook-migrate-behaviour`: both versions score 1.00.

2 cases measured the wrong thing. `storybook-test-behaviour` accepted a screenshot test only in the story file, but its own file is better. `storybook-audit-behaviour` accepted "HIGH" and "high", but not "High".

All runs for this comparison cost about 40 USD at list price, with the baseline, the trial runs and the judge.

## Triggers of the first version

Model: `claude-sonnet-5-5`, 1 run for each case, on 2026-12-22.

| Cases | Passed |
|---|---|
| A plain request, such as "Why is my canvas blank?" | 7 of 7 |
| A different subject | 7 of 7 |
| A near subject, such as a blank HTML canvas element or a user story | 7 of 7 |

The near subjects replaced the different subjects in the cases of this folder.

## Behaviour, with and without the skills

The model and the date are the same. The case files say 3 runs, as in the other plugins of the kit. These results come from 1 run with `--runs 1`.

The runner gives a score. It is not a fair comparison, because the run without the skills cannot run `devkit_storybook.facts`, and one check asks for it. Some file checks also accept one solution only. So the files of 12 runs went into a real Storybook 11.0.8 with the story tests and the static build. The 2 audit runs changed no file.

| Task | Score with | Score without | Result in a real Storybook |
|---|---|---|---|
| Close the open Guide items | 1.00 | 0.88 | Equal. Both work |
| Write the stories of a button | 1.00 | 0.67 | Better with the skills. Both pass the tests, but the run without them missed the 2 project rules in `AGENTS.md` |
| Add a screenshot test | 0.83 | 0.33 | Better with the skills. The image is made, the second run passes, and a visible change fails. Without them, Vitest stops at the start and no test runs |
| Find a planted fault | 1.00 | 0.60 | Equal. Both found the decorator and corrected it |
| Audit with 4 planted faults | 1.00 | 0.80 | Equal. Both found all 4 |
| Correct the configuration for version 11 | 1.00 | 0.00 | Better with the skills. The run without them changed nothing and said that it did not know version 11 |
| Write a local addon | 0.86 | 0.29 | Equal for the panel: both work. Worse with the skills in one part: that run also added a story that shows the wrong text |

## What the runs changed

- The run with the skills lost a point 2 times on correct code. The 2 checks are now wider: `screenshot-assertion` and `empty-text`.
- 6 of the 9 runs with the skills gave the project path without `--root` and got an error. `facts` and `audit` now accept both forms.
- The wrong text in the addon story came from a parameter with the value `undefined`. This fact is now in the references, with 2 facts about screenshot tests.

These corrections came after the runs. The behaviour cases did not run again. After the runs, the audit also got the rule `QA-14`, and the skills got small corrections from the review.

## Agents of team-build

One `worker` and one `developer` got a task that named no skill. Each one started as a subagent with `team-build` and `storybook-kit`.

| Agent | Task | Skill that it loaded |
|---|---|---|
| `worker` | A task card: add a story for a button | `storybook-kit:storybook-stories` |
| `developer` | The canvas of a component gallery is blank | `storybook-kit:storybook-debug` |

## Cost

| Run | USD |
|---|---|
| 14 trigger cases | 0.71 |
| 7 behaviour cases, with and without | 1.47 |
| 7 near cases | 0.24 |
| 2 agent runs | 0.50 |
| Total | 2.92 |

## Run them again

A run costs money, so ask the owner first. Run the commands in the root of the repo `ui-components-kit`. `DEVKIT` is the path of a clone of `odere-pro/agentic-dev-kit`. `MAX_USD` sets the limit of one command, and the default is 5.

```bash
make plugin evals PLUGIN=storybook-kit TAG=trigger DEVKIT=<path>
make plugin evals PLUGIN=storybook-kit TAG=no-trigger DEVKIT=<path>
make plugin evals PLUGIN=storybook-kit TAG=behaviour SCAFFOLD=1 DEVKIT=<path>
```

`make plugin evals` runs the plugin with its skills only. The comparison above also has a run without them, with the option `--ablation with-without` of `claude plugin eval`.

## Where the first runs were made

The runs of the first version were made in the marketplace `agentic-dev-kit`, before the plugin moved here.
