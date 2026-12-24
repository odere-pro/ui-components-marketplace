---
name: design-screen
description: "Turn a need into a plan for one screen, page, form or flow before any code exists: the user and the job, the one main action, the content in order, the layout, each state, the words, the keyboard path and a phone width. Use when asked to plan, design, sketch or lay out a new or changed screen, or to decide what goes on it and in which order, for any framework. Not for a screen that exists and needs a judgement (design-review), not for a palette (design-colour) and not for a chat or an agent interface (design-agent-ui)."
allowed-tools: Read, Glob, Grep, Edit, Write
---

# design-screen

Write the plan of one screen before the code. The plan names the job, the one main action, each state and the real words.

## Steps

1. Find the user, the job and the moment of use. Read the request, then the project files that tell them. If the job is not clear, ask one question. Do not ask about a detail that you can decide.
2. Find the rules of the project: a design guide, a type and space scale, colour roles, a component library. A project rule wins over a principle.
3. Write the job as one sentence with a result, such as "a clerk sends a reminder for an unpaid invoice". If the need has 2 jobs, make 2 plans.
4. Pick the one main action. Each other action is secondary or goes away (HIE-04, USE-07).
5. List the content that the job needs, in the order in which the user needs it. Remove each item that has no reason.
6. Group the content with space first, then choose the layout. Sketch it as text for a wide window and for 320 px (HIE-01, HIE-03, ACC-11).
7. Fill each row of the state table. If a state cannot occur, write the reason. Do not leave a cell empty.
8. Write the real words: the title, each label, the buttons, the empty state and each error message (CON-01 to CON-07). Write no sample text such as "Lorem ipsum" or "Title here".
9. Write the keyboard path from the first Tab to the end of the job. Say where focus goes after each action, dialog and error (ACC-07 to ACC-10).
10. Write the plan in the shape of references/plan-template.md. If the user names a file, write it there. If not, give the plan in the answer.
11. Read the plan again as a user with a phone, then with a slow connection, then with the keyboard only. Correct what fails.
12. In the answer, name the main action, the states that need a decision, what you assumed and what stays open.

## References and examples

- [references/plan-template.md](references/plan-template.md): the template, and how to fill each part.
- [examples/plan.md](examples/plan.md): a full plan for a reminder screen.
- The principles, by topic: [usability](../../references/usability.md), [hierarchy](../../references/hierarchy.md), [content](../../references/content.md), [accessibility](../../references/accessibility.md), [type and space](../../references/type-and-space.md) and [motion](../../references/motion.md). They are in `${CLAUDE_PLUGIN_ROOT}/references`. Read a topic before you cite its ID.

## Limits

- The skill has no command, because the job, the order and the words need judgement. It writes no code of the screen.
- A plan is a proposal until a person from the target group tries it. If nobody did, the plan says so.
- The plan names colour roles and no colour values. The skill `design-colour` picks and checks the values.
