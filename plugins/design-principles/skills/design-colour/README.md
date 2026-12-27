---
description: "The guide to the skill design-colour: colour roles for light and dark mode, with computed contrast."
tags: [readme, design-principles]
timestamp: 2026-12-23T12:00:00Z
---

# design-colour

Give each colour a role, then let code compute the ratio of each pair in each mode. No ratio comes from the model.

## What it does

The model picks the roles and the values. A command computes the contrast of each pair with the formula of the Web Content Accessibility Guidelines (WCAG) 2.2. It mixes a see-through colour with its ground and never rounds a ratio up. The answer is a table of roles with a value for each mode, and the output of the command.

## Commands

```bash
uv run python -m ui_principles.contrast --pairs tests/fixtures/palette-pairs.txt
```

## Code

| Module | Test |
|---|---|
| `src/ui_principles/contrast.py` | `src/ui_principles/test_contrast.py` |

## Evals

- `design-colour-trigger`
- `design-colour-behaviour`
- `design-colour-no-trigger`

## References and examples

- [references/roles.md](references/roles.md): the roles, the pairs to check and the format of the list.
- [examples/palette.md](examples/palette.md): a palette for light and dark mode.
- [examples/contrast.md](examples/contrast.md): an example run.

## Limits

- The command reads hex with 3, 4, 6 or 8 digits, `rgb()`, `hsl()` and `oklch()`. A colour name, `lab()` or `color-mix()` is bad input with exit code 2. Convert it with a tool, not from memory.
- An `oklch()` colour outside sRGB is also bad input, because each screen shows it differently. Lower its chroma, and run the command again.
- Text on a picture or on a gradient has no single ratio. Check the worst point, or put a solid ground below the text.
- A pass is the lowest limit. It does not say that the colours look good together.
- The skill gives values. It writes them to a file only when the user asks for that.
