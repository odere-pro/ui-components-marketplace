<script>
  import Button from '@odere-pro/svelte/Button.svelte';
  import Dialog from '@odere-pro/svelte/Dialog.svelte';

  let order = $state('order-1');
  const remove = () => {
    order = '';
  };
</script>

<p>{order || 'No order is open'}</p>
<Button label="Delete the order" data-ui-dialog-open="delete-order" />
<Dialog
  id="delete-order"
  title="Delete the order?"
  text="You cannot undo this."
  confirmLabel="Delete the order"
  cancelLabel="Cancel"
  destructive
  on:confirm={remove}
/>
