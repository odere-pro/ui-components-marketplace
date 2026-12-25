<script lang="ts">
  import Button from '@odere-pro/svelte/Button.svelte';
  import Field from '@odere-pro/svelte/Field.svelte';

  const stores = [
    { value: 'harbour', label: 'Harbour' },
    { value: 'station', label: 'Station' },
    { value: 'market', label: 'Market' },
  ];
</script>

<form method="post">
  <Field label="Number of the order" name="order" />
  <Field label="Store" name="store" value="station" options={stores} />
  <Button
    label="Send the order"
    seal
    onclick={(event) => event.currentTarget.form?.requestSubmit()}
  />
  <button type="submit" hidden>Send the order</button>
</form>
