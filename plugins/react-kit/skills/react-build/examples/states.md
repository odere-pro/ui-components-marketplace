---
description: "A table with its empty state and its error, for the skill react-build."
tags: [example, react-kit]
timestamp: 2026-12-27T17:30:00Z
---

# Example: a table with its empty state and its error

This is `tests/fixtures/shop-clean/src/pages/Orders.tsx` of the plugin. A test compares the 2.

```tsx
import { useState } from 'react';
import { add16 } from '@odere-pro/ui-components-kit-icons';
import Button from '@odere-pro/ui-components-kit-react/Button';
import DataTable from '@odere-pro/ui-components-kit-react/DataTable';
import EmptyState from '@odere-pro/ui-components-kit-react/EmptyState';
import ErrorNote from '@odere-pro/ui-components-kit-react/ErrorNote';
import Icon from '@odere-pro/ui-components-kit-react/Icon';
import styles from './blocks.module.css';

const first = [
  { order: 'order-1', result: 'Pass' },
  { order: 'order-2', result: 'Fail' },
];

export default function Orders() {
  const [orders, setOrders] = useState(first);
  const [failed, setFailed] = useState(false);
  const rows = orders.map(({ order, result }) => `${order},${result}`);
  const csv = ['order,result', ...rows].join('\n');
  const add = () =>
    setOrders((before) => [...before, { order: `order-${before.length + 1}`, result: 'Pass' }]);

  return (
    <div className={styles.blocks}>
      {/* A <button> in a comment is not markup. */}
      <Button label="Add an order" seal onClick={add}>
        <Icon svg={add16} />
      </Button>
      {failed ? (
        <ErrorNote
          errorLabel="Error."
          message="The orders didn't load. Try again."
          buttonLabel="Try again"
          onRetry={() => setFailed(false)}
        />
      ) : orders.length === 0 ? (
        <EmptyState
          title="No open orders"
          text="Add an order."
          buttonLabel="Add an order"
          level={2}
          onStart={add}
        />
      ) : (
        <DataTable caption="Open orders" csv={csv} badges={{ Pass: 'pass', Fail: 'fail' }} />
      )}
    </div>
  );
}
```

This is `tests/fixtures/shop-clean/src/pages/blocks.module.css` of the plugin. A test compares the 2.

```css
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
```
