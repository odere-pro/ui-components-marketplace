---
name: design-colour
description: "Choose, name and check the colours of an interface by role, in light and dark mode, with a contrast ratio that code computes. Use when asked for a palette, a colour scheme, colour roles or colour variables, a dark mode, an accent or a status colour, or when asked if a colour pair has enough contrast or passes WCAG, in any framework. Not for a review of a whole screen (design-review), not for the colours of a chart, and not for the theme file of a component library that has its own theme skill."
allowed-tools: Read, Glob, Grep, Bash(PYTHONPATH=* python3 -m ui_principles.contrast*)
---

# design-colour

Give each colour a role, then let code compute the ratio of each pair in each mode. No ratio comes from the model.

## Steps

1. Find the colours that exist: the variables, the brand colours and the places that use them. Read the design rules of the project first. A project rule wins.
2. If the request is only a check, list each pair and go to step 7.
3. List the roles that the interface needs with references/roles.md. Name each colour by its role, not by its hue (COL-05).
4. Pick the light values: neutrals first, then one accent, then the status colours (COL-04). Give each status a word or a shape too (COL-03).
5. Pick the dark values for the same roles. Use an off-white text on a dark grey ground, not pure white on near-black (COL-06).
6. List each pair that occurs on a screen, in each mode. references/roles.md has the pairs and the ones that people forget.
7. Run the `contrast` command on the list. Text needs 4.5 and large text needs 3. An edge, an icon and a focus ring also need 3 (COL-01, COL-02).
8. For each `FAIL`, move the lightness of one colour and run the command again. Do not lower the needed ratio to get a pass.
9. Give the table of roles with a value for each mode. Then copy the last output of the command in full. Name each pair that you did not check.

## Commands

- For one pair, run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_principles.contrast "<front>" "<ground>"`. Add `--need 3` for large text, an edge or an icon.
- For a see-through ground, add `--over "<the solid colour below it>"`. A see-through front is mixed with its ground.
- For many pairs, add `--pairs <file>`, or `--pairs -` to give the lines on the input. references/roles.md has the format.
- Put each colour in quotes. A shell reads `#` as the start of a comment.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/roles.md](references/roles.md): the roles, the pairs to check and the format of the list.
- [examples/palette.md](examples/palette.md): a palette for light and dark mode.
- [examples/contrast.md](examples/contrast.md): an example run.
- [colour](../../references/colour.md): the principles with their sources, in `${CLAUDE_PLUGIN_ROOT}/references`.

## Limits

- The command reads hex with 3, 4, 6 or 8 digits, `rgb()`, `hsl()` and `oklch()`. A colour name, `lab()` or `color-mix()` is bad input with exit code 2. Convert it with a tool, not from memory.
- An `oklch()` colour outside sRGB is also bad input, because each screen shows it differently. Lower its chroma, and run the command again.
- Text on a picture or on a gradient has no single ratio. Check the worst point, or put a solid ground below the text.
- A pass is the lowest limit. It does not say that the colours look good together.
- The skill gives values. It writes them to a file only when the user asks for that.
