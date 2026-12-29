---
description: "The guide to the skill design-review: a ranked list of design findings with a source for each."
tags: [readme, design-principles]
timestamp: 2026-12-23T12:00:00Z
---

# design-review

Give a ranked list of design findings. Each one names a place, a principle with its source, the effect on the user and a fix. Change no file.

## What it does

The model looks at a picture, a page or code and compares it with the 8 references. Code computes each contrast ratio. The report puts the worst finding first. It names each check that the input did not allow, such as the keyboard from a picture.

## Commands

```bash
uv run python -m ui_principles.contrast --pairs tests/fixtures/invite-pairs.txt
```

## Code

| Module | Test |
|---|---|
| `src/ui_principles/contrast.py` | `src/ui_principles/test_contrast.py` |

## Evals

- `design-review-trigger`
- `design-review-behaviour`
- `design-review-no-trigger`

## References and examples

- [references/report.md](references/report.md): what each input shows, the levels and the shape of the report.
- [examples/review.md](examples/review.md): a review of a page from its code.
- [examples/contrast.md](examples/contrast.md): an example run.

## Limits

- The skill reports and changes no file. The user picks the findings to correct.
- A picture shows no keyboard path, no focus, no text for a screen reader, no motion and no other state. The report lists them as not checked.
- The command reads hex, `rgb()`, `rgba()`, `hsl()`, `hsla()` and `oklch()` only. If a pair has another form, list it as not checked.
- A review finds probable faults. It does not replace a test with users or an accessibility audit.
