import Button from '@odere-pro/ui-components-kit-react/Button';
import Field from '@odere-pro/ui-components-kit-react/Field';

const stores = [
  { value: 'harbour', label: 'Harbour' },
  { value: 'station', label: 'Station' },
  { value: 'market', label: 'Market' },
];

export default function NewOrder() {
  return (
    <form method="post" action="/api/orders">
      <Field label="Number of the order" name="order" />
      <Field label="Store" name="store" defaultValue="station" options={stores} />
      <Button
        label="Send the order"
        seal
        onClick={(event) => event.currentTarget.form?.requestSubmit()}
      />
      <button type="submit" hidden>
        Send the order
      </button>
    </form>
  );
}
