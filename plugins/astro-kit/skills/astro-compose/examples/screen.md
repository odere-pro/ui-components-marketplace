---
description: "A screen with a filter, a question and an undo, for the skill astro-compose."
tags: [example, astro-kit]
timestamp: 2026-12-23T12:00:00Z
---

# Example: a screen with a filter, a question and an undo

This is `tests/fixtures/shop-clean/src/pages/stores.astro` of the plugin. A test compares the 2.

```astro
---
import { arrowUndo16 } from '@odere-pro/ui-components-kit-icons';
import Button from '@odere-pro/ui-components-kit-astro/Button.astro';
import DataTable from '@odere-pro/ui-components-kit-astro/DataTable.astro';
import Dialog from '@odere-pro/ui-components-kit-astro/Dialog.astro';
import FilterBar from '@odere-pro/ui-components-kit-astro/FilterBar.astro';
import Toast from '@odere-pro/ui-components-kit-astro/Toast.astro';
import App from '../layouts/App.astro';

const stores = `store,result
Harbour,Open
Station,Closed
Market,Open`;
const filters = [
  { value: '', label: 'All' },
  { value: 'Open', label: 'Open' },
  { value: 'Closed', label: 'Closed' },
];
---

<App title="Stores" lead="Each store and its state today." path="/stores/">
  <div class="blocks">
    <Button label="Archive the closed stores" data-ui-dialog-open="archive" />
    <FilterBar
      table="stores"
      label="Filter by state"
      count="{shown} of {total} rows in {caption}"
      filters={filters}
    />
    <DataTable id="stores" caption="Stores" csv={stores} filterColumns={['result']} />
  </div>
  <Dialog
    id="archive"
    title="Archive the closed stores?"
    text="They leave this list. You can undo it."
    confirmLabel="Archive the closed stores"
    cancelLabel="Cancel"
  />
  <Toast id="messages" closeLabel="Close the message">
    <Fragment slot="buttonIcon" set:html={arrowUndo16} />
  </Toast>
</App>

<style>
  .blocks {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: var(--ui-space-7);
  }
</style>

<script>
  import { toastMessages } from '@odere-pro/ui-components-kit-core';

  const send = async (archived: boolean) => {
    console.log('Send the new state to the server here', archived);
  };
  const tell = (message: string, actionLabel?: string) => {
    const toast = document.getElementById('messages');
    if (toast) toastMessages.showToast(toast, { message, actionLabel });
  };

  document.addEventListener('confirm', async ({ target }) => {
    if ((target as HTMLElement).id !== 'archive') return;
    await send(true);
    tell('The closed stores are in the archive', 'Undo');
  });
  document.addEventListener('action', async ({ target }) => {
    if ((target as HTMLElement).id !== 'messages') return;
    await send(false);
    tell('The closed stores are in the list again');
  });
</script>
```
