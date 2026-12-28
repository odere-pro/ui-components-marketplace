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
