---
description: "A screen with a filter, a question and an undo, for the skill svelte-compose."
tags: [example, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Example: a screen with a filter, a question and an undo

This is `tests/fixtures/shop-clean/src/routes/stores/+page.svelte` of the plugin. A test compares the 2.

```svelte
<script lang="ts">
  import { arrowUndo16 } from '@odere-pro/ui-components-kit-icons';
  import Button from '@odere-pro/ui-components-kit-svelte/Button.svelte';
  import DataTable from '@odere-pro/ui-components-kit-svelte/DataTable.svelte';
  import Dialog from '@odere-pro/ui-components-kit-svelte/Dialog.svelte';
  import FilterBar from '@odere-pro/ui-components-kit-svelte/FilterBar.svelte';
  import Toast from '@odere-pro/ui-components-kit-svelte/Toast.svelte';

  const stores = `store,result
Harbour,Open
Station,Closed
Market,Open`;
  const filters = [
    { value: '', label: 'All' },
    { value: 'Open', label: 'Open' },
    { value: 'Closed', label: 'Closed' },
  ];
  let message: string | undefined = $state();
  let canUndo = $state(false);

  const send = async (archived: boolean) => {
    console.log('Send the new state to the server here', archived);
  };
  const tell = (text?: string, undo = false) => {
    message = text;
    canUndo = undo;
  };
  const archive = async () => {
    await send(true);
    tell('The closed stores are in the archive', true);
  };
  const undo = async () => {
    await send(false);
    tell('The closed stores are in the list again');
  };
</script>

<div class="blocks">
  <Button label="Archive the closed stores" data-ui-dialog-open="archive" />
  <FilterBar
    table="stores"
    label="Filter by state"
    count={'{shown} of {total} rows in {caption}'}
    {filters}
  />
  <DataTable id="stores" caption="Stores" csv={stores} filterColumns={['result']} />
</div>
<Dialog
  id="archive"
  title="Archive the closed stores?"
  text="They leave this list. You can undo it."
  confirmLabel="Archive the closed stores"
  cancelLabel="Cancel"
  onconfirm={archive}
/>
<Toast
  {message}
  actionLabel={canUndo ? 'Undo' : undefined}
  closeLabel="Close the message"
  onaction={undo}
  ondismiss={() => tell()}
>
  {#snippet buttonIcon()}{@html arrowUndo16}{/snippet}
</Toast>

<style>
  .blocks {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: var(--ui-space-7);
  }
</style>
```
