<script lang="ts">
  import Button from '@odere-pro/ui-components-kit-svelte/Button.svelte';
  import Field from '@odere-pro/ui-components-kit-svelte/Field.svelte';

  const stores = [
    { value: 'harbour', label: 'Harbour' },
    { value: 'station', label: 'Station' },
  ];
</script>

<div class="blocks">
  <div>
    <button type="button" popovertarget="actions">More actions</button>
    <div id="actions" popover="auto" role="menu">
      <button type="button" role="menuitem">Copy the report</button>
      <button type="button" role="menuitem">Delete the report</button>
    </div>
  </div>
  <form method="post" enctype="multipart/form-data">
    <Field label="Name of the report" name="report" />
    <Field label="Store" name="store" options={stores} />
    <label for="day">Day</label>
    <select id="day" name="day">
      <option value="monday">Monday</option>
      <option value="friday">Friday</option>
    </select>
    <label for="share">Share of the orders</label>
    <input id="share" name="share" type="range" />
    <label for="note">Note</label>
    <textarea id="note" name="note"></textarea>
    <label for="prices">Price list</label>
    <input id="prices" name="prices" type="file" />
    <Button
      label="Send the report"
      seal
      onclick={(event) => event.currentTarget.form?.requestSubmit()}
    />
    <button type="submit" hidden>Send the report</button>
  </form>
</div>

<style>
  .blocks {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: var(--ui-space-7);
  }
</style>
