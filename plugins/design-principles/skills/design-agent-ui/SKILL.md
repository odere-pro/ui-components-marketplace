---
name: design-agent-ui
description: "Design the interface around an AI agent: a chat, a task list, the activity of its tools, an approval, a result to accept or a run that failed, so that the user sees progress, keeps control, can judge the result and can undo it. Use when asked to design or improve how people start, watch, stop, approve, correct or trust the work of an agent, an assistant or a copilot, in any framework. Use it also for the question when an assistant with tools must ask before it acts, or what people see while it works. Not for the code of the agent, its prompts or its tools, and not for a screen with no AI in it (design-screen)."
allowed-tools: Read, Glob, Grep, Edit, Write
---

# design-agent-ui

Design each moment of a run: start, plan, work, approval, result and failure. In each one, the user sees the state and has a control.

## Steps

1. Find what the agent does, for whom, and what a mistake costs. If the code or a list of its tools exists, read it. If the actions are not clear, ask one question.
2. Fill the action table of references/moments.md. Each tool gets one row: what it changes, what it costs, who sees it and the way back.
3. Give each action one control with the rules below that table: run at once, run with Undo, or wait for approval (AGT-05, AGT-06).
4. Design the start: one line on what the agent can and cannot do, and starter prompts that work (AGT-01).
5. Design the work: planned steps, the current step, done steps, and one row that folds for each tool call. Match the progress to the wait (AGT-02, MOT-02).
6. Place Stop. It stays in one place, works at each moment of a run and keeps the partial result (AGT-04).
7. Design the approval: the real change, its cost, who gets it, and buttons that name the action. Nothing changes before the user approves.
8. Design the result: Edit, Retry and Undo, a source for each claim, and a label on what the agent made (AGT-07, AGT-08, AGT-09).
9. Design the failure: the cause, the last good step, a retry from that step and the way by hand (AGT-10).
10. Write the keyboard path, and what a screen reader says during the stream and at its end (AGT-03, AGT-11).
11. Write the design in the shape of references/moments.md, with the real words. If the user names a file, write it there. If not, give it in the answer. List what you assumed.

## References and examples

- [references/moments.md](references/moments.md): the action table, the rules for a control, the 6 moments and the shape of the design.
- [examples/design.md](examples/design.md): the design for an agent that pays invoices.
- The principles, by topic: [agent-ui](../../references/agent-ui.md), [motion](../../references/motion.md), [content](../../references/content.md), [usability](../../references/usability.md) and [accessibility](../../references/accessibility.md). They are in `${CLAUDE_PLUGIN_ROOT}/references`. Read a topic before you cite its ID.

## Limits

- The skill has no command, because the risk of an action and the words need judgement. It writes no code.
- An approval in the interface is not a security control. The code of the agent must also refuse the action before the approval.
- The sources for agent interfaces are guidelines and collections of patterns, not standards. Test the design with users.
