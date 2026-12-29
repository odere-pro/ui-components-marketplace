---
description: "Record of the evals of docs-kit: the results of each version, the cost and the limits."
tags: [eval, docs-kit, docs]
timestamp: 2026-12-29T22:27:02Z
---

# Evals of docs-kit

Bottom line: no case ran with a model for `docs-kit`. 6 cases came from `astro-kit` with the skill. Their last run was with the old skill `astro-docs`.

## Version 0.1.0: no run

- A run costs money, so the owner starts it (hard rule 11 of the repository).
- The 6 cases changed their names, their skill name and their command patterns. No model ran with the new text.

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
