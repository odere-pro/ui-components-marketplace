---
description: "Design checks: the commands contrast and sources."
tags: [agents, ui_principles]
timestamp: 2026-12-23T12:00:00Z
---

# ui_principles

**Bottom line:** This package has 2 commands: `contrast` and `sources`. Each one reads only, prints plain text and exits 0 on pass, 1 on a finding and 2 on bad input.

## Why

A model estimates a contrast ratio and gets it wrong near the limit. Code computes it. A principle with no source is an opinion, so code also checks that each principle has one.

## How

| File | What it holds |
|---|---|
| `inputs.py` | `BadInput`, the error for exit 2. `read` and `plural` |
| `colour.py` | `Colour`, `parse`, `blend`, `ratio` and `hex_text`: the reader of a colour and the formula of the Web Content Accessibility Guidelines (WCAG) 2.2 |
| `oklch.py` | `srgb`: the sRGB channels of an `oklch()` colour, or `None` when the colour is outside sRGB |
| `pairs.py` | `Pair` and `Result`, `measure` for one pair, `measure_all` for the lines of a file, `need` for the needed ratio and `line` for the output |
| `contrast.py` | The command `contrast` |
| `principles.py` | `principles`: the rows of a reference table. `cites`: the IDs in a text |
| `sources.py` | The command `sources`, with the codes `PR-01` to `PR-06` |

- **Never a false pass:** the result compares the exact ratio with the needed one. The printed ratio is cut after 2 digits and not rounded, so 4.4999 shows as 4.49.
- **Bad input stops the run:** if one line of a file is bad, the command prints no result at all.
- **See-through colours:** a front is mixed with its ground. A see-through ground needs `--over`, because its true colour depends on the page below it. The mix is not rounded to 8 bits.
- **Strict colours:** CSS cuts `rgb(300, 0, 0)` to 255. Here it is bad input, because it is probably a typing error.
- **Outside sRGB:** an `oklch()` colour can be one that sRGB does not have. Each screen shows it differently, so it is bad input and not a cut colour. A miss of less than half an 8-bit step is rounding, and it passes.
- **The constants of `oklch.py`:** they are the matrices of CSS Color 4 with 7 decimals. The error is far below 1 step of an 8-bit colour.
- **Hex with no `#`:** it is accepted, because a shell removes an open `#777`.
- **The formula:** the luminance uses the limit 0.04045 of WCAG 2.2. The weights are integers over 10000, so white is exactly 1 and the highest ratio is exactly 21.

| Requirement | What it covers |
|---|---|
| `DP-01` | The colour reader |
| `DP-02` | The ratio and the mix of a see-through colour |
| `DP-03` | One pair and the exit codes |
| `DP-04` | Many pairs |
| `DP-05` | Each principle has an ID and a source |
| `DP-06` | The skills cite known IDs |
| `DP-07` | The references of this plugin pass, and the plugin runs alone |
| `DP-08` | The examples of the skills |

| Code | Finding of `sources` |
|---|---|
| `PR-01` | A principle has no ID with 3 capitals, a line and 2 digits |
| `PR-02` | A principle has no link to an `https` address |
| `PR-03` | An ID occurs 2 times |
| `PR-04` | A principle has no text |
| `PR-05` | A reference has no table with the columns ID, Principle and Source |
| `PR-06` | A skill cites an ID that is in no reference |

### Add a principle

1. Read the primary source.
2. Add a row at the end of the table in `references/<topic>.md`, with the next free number. Never use a number again, because a review of last year cites it.
3. Run `python3 -m ui_principles.sources`.
