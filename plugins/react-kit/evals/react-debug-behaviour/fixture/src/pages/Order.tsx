import { useState } from 'react';
import Button from '@odere-pro/ui-components-kit-react/Button';
import Field from '@odere-pro/ui-components-kit-react/Field';

export default function Order({ order }: { order: { id: string; store: string } }) {
  const [title] = useState(`Order ${order.id}`);

  return (
    <>
      <title>{title}</title>
      <h1>{title}</h1>
      <form method="post" action="/api/orders">
        <Field label="Store" name="store" defaultValue={order.store} />
        <Button
          label="Save the order"
          seal
          onClick={(event) => event.currentTarget.form?.requestSubmit()}
        />
      </form>
    </>
  );
}
