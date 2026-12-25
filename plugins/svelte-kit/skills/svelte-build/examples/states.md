---
description: "A table with its empty state and its error, for the skill svelte-build."
tags: [example, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Example: a table with its empty state and its error

This is `tests/fixtures/shop-clean/src/routes/+page.svelte` of the plugin. A test compares the 2.

```svelte
<script lang="ts">
  import { add16 } from '@odere-pro/ui-components-kit-icons';
  import Button from '@odere-pro/ui-components-kit-svelte/Button.svelte';
  import DataTable from '@odere-pro/ui-components-kit-svelte/DataTable.svelte';
  import EmptyState from '@odere-pro/ui-components-kit-svelte/EmptyState.svelte';
  import ErrorNote from '@odere-pro/ui-components-kit-svelte/ErrorNote.svelte';

  let orders = $state([
    { order: 'order-1', result: 'Pass' },
    { order: 'order-2', result: 'Fail' },
  ]);
  let failed = $state(false);
  const csv = $derived(
    ['order,result', ...orders.map(({ order, result }) => `${order},${result}`)].join('\n'),
  );
  const add = () => orders.push({ order: `order-${orders.length + 1}`, result: 'Pass' });
  const load = () => {
    failed = false;
  };
</script>

<div class="blocks">
  <!-- A <button> in a comment is not markup. -->
  <Button label="Add an order" seal onclick={add}>{@html add16}</Button>
  {#if failed}
    <ErrorNote
      errorLabel="Error."
      message="The orders didn't load. Try again."
      buttonLabel="Try again"
      onretry={load}
    />
  {:else if orders.length === 0}
    <EmptyState
      title="No open orders"
      text="Add an order."
      buttonLabel="Add an order"
      level={2}
      onstart={add}
    />
  {:else}
    <DataTable caption="Open orders" {csv} badges={{ Pass: 'pass', Fail: 'fail' }} />
  {/if}
</div>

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
```
