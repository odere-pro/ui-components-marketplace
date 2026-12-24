---
description: "Open items of ui_principles."
tags: [todo, ui_principles]
timestamp: 2026-12-23T12:00:00Z
---

# TODO: ui_principles

**Bottom line:** 4 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| `contrast` does not read `hsl()`, `oklch()` or colour names | Many projects use `oklch()`. The conversion fits the standard library, but colours outside sRGB need a rule | owner |
| `contrast` does not find the pairs in a style sheet | Only a browser knows which text is on which ground. The model lists the pairs | owner |
| No code checks that a source address still answers | Plugin code opens no network. A person or a job outside the plugin can do it | owner |
| `make plugin new` refuses a module with no `devkit_` name | The maker is in `agentic-dev-kit`. The command parts of 2 skills are written by hand, and tests check them | owner |
