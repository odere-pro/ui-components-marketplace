<script lang="ts">
  import '../styles/theme.css';
  import { resolve } from '$app/paths';
  import { page } from '$app/state';
  import { mode } from '@odere-pro/ui-components-kit-core';
  import AppNav from '@odere-pro/ui-components-kit-svelte/AppNav.svelte';
  import Frame from '@odere-pro/ui-components-kit-svelte/Frame.svelte';
  import ModeSwitch from '@odere-pro/ui-components-kit-svelte/ModeSwitch.svelte';
  import PageTitle from '@odere-pro/ui-components-kit-svelte/PageTitle.svelte';

  const { children } = $props();
  const prePaint = `<script>${mode.prePaint}</${'script'}>`;
  const pages = $derived([
    { label: 'Orders', href: resolve('/'), icon: 'folder', current: page.route.id === '/' },
    { label: 'Stores', href: resolve('/stores'), icon: 'folder', current: page.route.id === '/stores' },
  ]);
</script>

<svelte:head>
  <title>{page.data.title}</title>
  {@html prePaint}
</svelte:head>

<Frame leftLabel="Pages" skipLabel="Skip to the content">
  {#snippet left()}
    <AppNav label="Pages" appName="Store desk" menuLabel="List of pages" items={pages} />
    <ModeSwitch
      dark="Dark"
      light="Light"
      toDark="Switch to dark mode"
      toLight="Switch to light mode"
    />
  {/snippet}
  {#snippet header()}
    <PageTitle title={page.data.title} lead={page.data.lead} />
  {/snippet}
  {@render children()}
</Frame>
