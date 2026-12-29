---
name: design-review
description: "Review an existing interface against sourced design principles: a screen, a mock-up, a screenshot or the code of a page or a component, in any framework. It ranks the findings, the worst first, each with the place, the principle, the source, the effect on the user and a fix, and it says what it was not able to see. Use when asked to review, critique or assess a design, to check usability or accessibility, or to say what is wrong with how a page looks, reads or works. It reports and changes no file. Not for a plan of a new screen (design-screen), not for one colour pair (design-colour), not for the stories or the setup of a Storybook, and not for code quality."
allowed-tools: Read, Glob, Grep, Bash(PYTHONPATH=* python3 -m ui_principles.contrast*)
---

# design-review

Give a ranked list of design findings. Each one names a place, a principle with its source, the effect on the user and a fix. Change no file.

## Steps

1. Name the input: a picture, a page in a browser, or code. The first table of references/report.md tells what each input can and cannot show.
2. Find the user and the main job of the screen. If the request does not tell, write what you assume.
3. Read the rules of the project, such as a design guide. A written project rule wins over a principle. If they conflict, write a question, not a finding.
4. Do the main job on the screen, step by step. Note each place where the user stops, guesses or can lose work.
5. Go through the references that fit, one after the other. For a chat or an agent, add `agent-ui`.
6. If the input is code with colour values, run the `contrast` command on each pair that occurs. Copy the ratio. Do not estimate a ratio from a picture: write "looks low, not measured".
7. Look for each absent state: empty, slow, failed, long text, many items and no permission.
8. Keep a finding only if you can name its place and its effect on the user. Remove a finding that is only taste.
9. Give each finding a level from references/report.md, and put the worst first. If several findings have one cause, join them.
10. Write the report in the shape of references/report.md. End with what to keep, what you did not check, and the questions.

## Commands

- For one pair, run `PYTHONPATH=${CLAUDE_PLUGIN_ROOT}/src python3 -m ui_principles.contrast "<front>" "<ground>"`. Add `--need 3` for large text, an edge or an icon.
- For many pairs, add `--pairs -` and give one line for each pair on the input: `<name> | <front> | <ground> | <need>`. The command then needs no file.
- Put each colour in quotes. A shell reads `#` as the start of a comment.
- Run each command alone and in the form above. A permission rule allows that form, and refuses a shell variable or a second command.

## References and examples

- [references/report.md](references/report.md): what each input shows, the levels and the shape of the report.
- [examples/review.md](examples/review.md): a review of a page from its code.
- [examples/contrast.md](examples/contrast.md): an example run.
- The principles, by topic: [accessibility](../../references/accessibility.md), [usability](../../references/usability.md), [content](../../references/content.md), [hierarchy](../../references/hierarchy.md), [colour](../../references/colour.md), [type and space](../../references/type-and-space.md), [motion](../../references/motion.md) and [agent-ui](../../references/agent-ui.md). They are in `${CLAUDE_PLUGIN_ROOT}/references`. The last column of each table says how to check.

## Limits

- The skill reports and changes no file. The user picks the findings to correct.
- A picture shows no keyboard path, no focus, no text for a screen reader, no motion and no other state. The report lists them as not checked.
- The command reads hex, `rgb()`, `rgba()`, `hsl()`, `hsla()` and `oklch()` only. If a pair has another form, list it as not checked.
- A review finds probable faults. It does not replace a test with users or an accessibility audit.
