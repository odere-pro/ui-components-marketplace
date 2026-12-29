---
description: "The guide to the plugin docs-kit: skills to make, check and publish a live docs site with the @odere-pro components."
tags: [readme, docs-kit]
timestamp: 2026-12-29T22:27:02Z
---

# docs-kit

Bottom line: docs-kit gives an agent the method to make a live docs site for any repository, to check it and to publish it. This version holds the plugin only. The skills and the commands come with the next changes.

## Install

```bash
claude plugin marketplace add odere-pro/ui-components-marketplace
claude plugin install docs-kit@ui-components-marketplace --scope project
```

The install also brings `design-principles` and `astro-kit`, because Astro is the default library of a site.

## Limits

- The plugin holds the name of each component, and no prop. A skill reads each prop from the facts of the installed packages.
