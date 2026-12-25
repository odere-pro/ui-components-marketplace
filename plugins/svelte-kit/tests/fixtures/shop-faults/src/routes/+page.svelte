<script lang="ts">
  import '@odere-pro/ui-components-kit-css/theme.css';
  import Button from '@odere-pro/ui-components-kit-svelte/Button.svelte';
  import Dialog from '@odere-pro/ui-components-kit-svelte/Dialog.svelte';

  const orders = ['order-1', 'order-2'];
  const send = () => console.log('Send the orders here');
</script>

<h1>Open orders</h1>
<h3>Orders of today</h3>
<table>
  <tbody>
    {#each orders as order (order)}
      <tr><td>{order}</td><td><button>Don't send</button></td></tr>
    {/each}
  </tbody>
</table>
<input type="text" name="search" />
<Button label="Add an order" seal />
<Button label="Send the orders" variant="primary" seal data-ui-dialog-open="send" />
<Dialog
  id="send"
  title="Send the orders?"
  confirmLabel="Send the orders"
  cancelLabel="Cancel"
  on:confirm={send}
/>

<style>
  table {
    color: #cccccc;
    padding: 12px;
  }

  :global(.ui-button) {
    border-radius: 0;
  }
</style>
