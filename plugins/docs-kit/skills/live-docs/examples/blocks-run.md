---
description: "Example run of the blocks command for the skill live-docs: the closed list against the facts of the 3 libraries."
tags: [example, docs-kit]
timestamp: 2026-12-30T03:50:00Z
---

# Example: `python3 -m ui_docs blocks --root tests/fixtures`

The closed list of blocks against the installed facts. The folder has the facts of version 1.0.0 of the 3 libraries, and no pattern for live docs. A test runs this command from the plugin folder and compares the output with this page.

```text
library: @odere-pro/ui-components-kit-astro 1.0.0, facts in node_modules/@odere-pro/ui-components-kit-astro/dist/facts
library: @odere-pro/ui-components-kit-svelte 1.0.0, facts in node_modules/@odere-pro/ui-components-kit-svelte/dist/facts
library: @odere-pro/ui-components-kit-react 1.0.0, facts in node_modules/@odere-pro/ui-components-kit-react/dist/facts
shell: Frame, Kicker, PartNav, Popover, ProgressBar, Toc, PartMenu, SearchDialog, Button, PageFoot, Link
landing: PageTitle, CardGrid, Card, Link
text: Part, Section, Markdown, Callout, List
steps-with-commands: Section, List, InlineCommand, CopyButton, Callout
result-tiles: StatTiles, Badge
diagram-with-a-key: Figure, Table, Link
budget-chart: BarChart, Table
command-reference: FilterBar, Table, InlineCommand
api-reference: Table, Badge, CopyButton, Callout
data-table: FilterBar, Table
questions: FilterBar, Section, Link
document-list: List, Link
document-page: Frame, AppNav, Breadcrumbs, Markdown, Toc, PageFoot
pattern: the facts of astro have no pattern for live docs, so this list applies
pattern: the facts of svelte have no pattern for live docs, so this list applies
pattern: the facts of react have no pattern for live docs, so this list applies
blocks: 13 blocks, 29 components, 0 not in the facts
```

Exit code: 0.
