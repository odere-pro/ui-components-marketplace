---
description: "A screen with a filter, a question and an undo, for the skill react-compose."
tags: [example, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Example: a screen with a filter, a question and an undo

This is `tests/fixtures/shop-clean/src/pages/Stores.tsx` of the plugin. A test compares the 2.

```tsx
import { useState } from 'react';
import { arrowUndo16 } from '@odere-pro/ui-components-kit-icons';
import Button from '@odere-pro/ui-components-kit-react/Button';
import DataTable from '@odere-pro/ui-components-kit-react/DataTable';
import Dialog from '@odere-pro/ui-components-kit-react/Dialog';
import FilterBar from '@odere-pro/ui-components-kit-react/FilterBar';
import Icon from '@odere-pro/ui-components-kit-react/Icon';
import Toast from '@odere-pro/ui-components-kit-react/Toast';
import styles from './blocks.module.css';

const stores = `store,result
Harbour,Open
Station,Closed
Market,Open`;
const filters = [
  { value: '', label: 'All' },
  { value: 'Open', label: 'Open' },
  { value: 'Closed', label: 'Closed' },
];

const send = async (archived: boolean) => {
  console.log('Send the new state to the server here', archived);
};

export default function Stores() {
  const [message, setMessage] = useState<string>();
  const [canUndo, setCanUndo] = useState(false);

  const tell = (text?: string, undo = false) => {
    setMessage(text);
    setCanUndo(undo);
  };
  const archive = async () => {
    await send(true);
    tell('The closed stores are in the archive', true);
  };
  const undo = async () => {
    await send(false);
    tell('The closed stores are in the list again');
  };

  return (
    <>
      <div className={styles.blocks}>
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
        onConfirm={archive}
      />
      <Toast
        message={message}
        actionLabel={canUndo ? 'Undo' : undefined}
        closeLabel="Close the message"
        buttonIcon={<Icon svg={arrowUndo16} />}
        onAction={undo}
        onDismiss={() => tell()}
      />
    </>
  );
}
```
