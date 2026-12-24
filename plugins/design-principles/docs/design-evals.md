---
description: "Record of the evals of design-principles: the results before and after version 0.2.0, the cases with no gain, the cost and the limits."
tags: [eval, design-principles, docs]
timestamp: 2026-12-23T19:30:00Z
---

# Evals of design-principles

Bottom line: `design-screen` is better in version 0.2.0: each answer now names the main action, and no answer did before. The other 3 skills show no change.

## How the runs were made

Model: `claude-sonnet-5-6`, on 2026-12-23. Each behaviour case ran 3 times. Each trigger case and each near case ran 1 time. A cell gives the mean score. If the runs differ, it also gives the lowest and the highest score.

- "Old skills" is version 0.1.0, before the change. "New skills" is version 0.2.0.
- "Old case" is the text of the case before the change. An empty comparison says why: `same case` or `new case`.
- 3 runs are a small sample. A difference of 1 judge vote in 1 run is noise.

## Behaviour

| Case | Old skills, old case | Old skills, present case | New skills |
|---|---|---|---|
| `design-agent-ui-behaviour` | 0.86 | 1.00 | 1.00 |
| `design-colour-behaviour` | 1.00 | same case | 1.00 |
| `design-review-behaviour` | 1.00 | same case | 1.00 |
| `design-screen-behaviour` | 0.62 | 0.88 | 1.00 |

## Triggers

Each of the 4 trigger cases scored 1.00, before and after the change. No skill started on a near request.

| Case | Old skills, old case | Old skills, present case | New skills |
|---|---|---|---|
| `design-agent-ui-no-trigger` | 1.00 | same case | 0.50 |
| `design-colour-no-trigger` | 1.00 | same case | 1.00 |
| `design-review-no-trigger` | 0.50 | 1.00 | 1.00 |
| `design-screen-no-trigger` | 1.00 | same case | 1.00 |

The 0.50 of `design-agent-ui-no-trigger` comes from the judge. The answer was a right prompt with 4 labels, and the skill did not start.

## Cases with no gain

- `design-colour-behaviour` and `design-review-behaviour`: both versions score 1.00.
- `design-agent-ui-behaviour`: the old score was low only because the judge read the answer and not the file. With the corrected case, both versions score 1.00.
- A part of the gain of `design-screen-behaviour` also comes from the corrected case. The gain of the skill is the step from 0.88 to 1.00.

## Corrected cases

| Case | Fault of the case |
|---|---|
| `design-screen-behaviour` | A check wanted one exact name for a row of the plan. The judge read the answer and not the plan file |
| `design-agent-ui-behaviour` | The judge read the answer and not the design file |
| `design-review-no-trigger` | The judge refused a right review of the code. A pattern replaces it |

## Cost

All runs for this comparison cost about 16 USD at list price, with the baseline, the trial runs and the judge.

## Limits

- The cases have planted facts and one request each. They do not measure the quality of a design.
- To run the cases again, use `make plugin evals PLUGIN=design-principles TAG=behaviour SCAFFOLD=1` in the repo. A run costs money, so ask the owner first.
