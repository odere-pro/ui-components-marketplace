---
type: llm
weight: 1
focus: { source: file, path: docs/agent-ui.md }
---

The design lists each of the 4 actions of the agent with a control. The refund and the sent email wait for approval, and the approval shows the amount or the text. The label and the draft run without a confirmation and can be undone. Stop is available for the whole run. The failure state has the cause, the last good step and a next step. It holds no code.
