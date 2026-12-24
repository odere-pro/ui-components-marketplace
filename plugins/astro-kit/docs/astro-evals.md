---
description: "Record of the evals of astro-kit: the results before and after version 0.2.0, the cases with no gain, the cost and the limits."
tags: [eval, astro-kit, docs]
timestamp: 2026-12-23T19:30:00Z
---

# Evals of astro-kit

Bottom line: version 0.2.0 is equal or better in each behaviour case, but most gains are small. The largest gain is in the report of a new screen: it names the components. 3 of the 5 new cases show no gain over the old skills.

## How the runs were made

Model: `claude-sonnet-5-6`, on 2026-12-23. Each behaviour case ran 3 times. Each trigger case and each near case ran 1 time. A cell gives the mean score. If the runs differ, it also gives the lowest and the highest score.

- "Old skills" is version 0.1.0, before the change. "New skills" is version 0.2.0.
- "Old case" is the text of the case before the change. An empty comparison says why: `same case` or `new case`.
- 3 runs are a small sample. A difference of 1 judge vote in 1 run is noise.

## Behaviour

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

## Cases that load 2 plugins

These 3 cases are in `tests/evals/` of the repo, because a case in a plugin can load only that plugin. The old skills also had both plugins loaded.

| Case | Old skills, old case | Old skills, present case | New skills |
|---|---|---|---|
| `astro-build-story` | new case | 1.00 | 1.00 |
| `astro-check-design` | new case | 0.95 (0.86 to 1.00) | 1.00 |
| `astro-compose-plan` | new case | 1.00 | 1.00 |

## Triggers

Each of the 8 trigger cases and each of the 8 near cases scored 1.00, before and after the change.

## Cases with no gain

- `astro-check-packages`, `astro-build-story` and `astro-compose-plan`: the old skills also score 1.00. The model finds the undeclared package and calls the second plugin without the new text.
- `astro-build-behaviour` and `astro-check-behaviour`: the old score was low only because the case measured the wrong thing. With the corrected case, both versions score 1.00.
- `astro-debug-phone` and `astro-check-design`: the old skills failed 1 run of 3. This is a weak sign, not a proof.
- `astro-debug-behaviour` and `astro-setup-behaviour`: the mean is equal. The judge fails a right answer in 1 run of 3.

## Corrected cases

| Case | Fault of the case |
|---|---|
| `astro-build-behaviour` | A check hit the word `button` in a comment of the page. The judge asked for an explanation that the request did not name |
| `astro-check-behaviour` | A check accepted only `DataTable`. The component `Table` is also right, because the rows have buttons |
| `astro-compose-behaviour` | The judge read the answer for a fact that is in the file |

## Cost

All runs for this comparison cost about 36 USD at list price, with the baseline, the trial runs and the judge. The cases with 2 plugins cost about 20 USD more, with 1 run that took the wrong cases by mistake.

## Limits

- The app of the cases has no installed Astro, so no run built a page. The faults behind `AK-09` and `AK-10` were seen in a real app and measured in a browser.
- `make plugin evals PLUGIN=astro-kit TAG=behaviour SCAFFOLD=1` runs the cases again. `PLUGIN=joined SCAFFOLD=1` runs the cases with 2 plugins. A run costs money, so ask the owner first.
