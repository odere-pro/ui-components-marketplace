<script lang="ts">
  import Button from '@odere-pro/ui-components-kit-svelte/Button.svelte';
  import Field from '@odere-pro/ui-components-kit-svelte/Field.svelte';
  import type { PageProps } from './$types';

  const { data }: PageProps = $props();
  let title = $state(`Order ${data.id}`);
</script>

<svelte:head><title>{title}</title></svelte:head>

<h1>{title}</h1>
<form method="post">
  <Field label="Store" name="store" value={data.store} />
  <Button
    label="Save the order"
    seal
    onclick={(event) => event.currentTarget.form?.requestSubmit()}
  />
</form>
