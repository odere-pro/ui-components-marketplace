import { useState } from 'react';
import Button from '@odere-pro/ui-components-kit-react/Button';
import Dialog from '@odere-pro/ui-components-kit-react/Dialog';

export default function Order() {
  const [order, setOrder] = useState('order-1');
  const remove = () => setOrder('');

  return (
    <>
      <p>{order || 'No order is open'}</p>
      <Button label="Delete the order" data-ui-dialog-open="delete-order" />
      <Dialog
        id="delete-order"
        title="Delete the order?"
        text="You cannot undo this."
        confirmLabel="Delete the order"
        cancelLabel="Cancel"
        destructive
        onconfirm={remove}
      />
    </>
  );
}
