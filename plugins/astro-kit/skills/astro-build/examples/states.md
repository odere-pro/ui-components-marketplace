---
description: "A table with its empty state and its error, for the skill astro-build."
tags: [example, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# Example: a table with its empty state and its error

This is `tests/fixtures/shop-clean/src/pages/index.astro` of the plugin. A test compares the 2.

```astro
---
import { add16 } from '@odere-pro/ui-components-kit-icons';
import Button from '@odere-pro/ui-components-kit-astro/Button.astro';
import DataTable from '@odere-pro/ui-components-kit-astro/DataTable.astro';
import EmptyState from '@odere-pro/ui-components-kit-astro/EmptyState.astro';
import ErrorNote from '@odere-pro/ui-components-kit-astro/ErrorNote.astro';
import App from '../layouts/App.astro';

const orders = [
  { order: 'order-1', result: 'Pass' },
  { order: 'order-2', result: 'Fail' },
];
const failed = false;
const csv = ['order,result', ...orders.map(({ order, result }) => `${order},${result}`)].join('\n');
---

<App title="Open orders" lead="Each order that is not closed yet." path="/">
  <div class="blocks">
    {/* A <button> in a comment is not markup. */}
    <Button id="add" label="Add an order" seal><Fragment set:html={add16} /></Button>
    {failed ? (
      <ErrorNote errorLabel="Error" message="The orders didn't load." buttonLabel="Try again" />
    ) : orders.length === 0 ? (
      <EmptyState title="No open orders" text="Add an order." buttonLabel="Add an order" level={2} />
    ) : (
      <DataTable caption="Open orders" csv={csv} badges={{ Pass: 'pass', Fail: 'fail' }} />
    )}
  </div>
</App>

<style>
  .blocks {
    display: grid;
    grid-template-columns: minmax(min(100%, 340px), 1fr);
    gap: var(--ui-space-7);
    border: 1px solid var(--ui-color-line);
  }

  @media print {
    .blocks {
      color: black;
    }
  }
</style>

<script>
  const text = '<table>';
  document.getElementById('add')?.addEventListener('click', () => console.log(text));
</script>
```
