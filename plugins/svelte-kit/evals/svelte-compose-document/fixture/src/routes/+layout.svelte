<script lang="ts">
  import '@odere-pro/ui-components-kit-css/theme.css';
  import { mode } from '@odere-pro/ui-components-kit-core';

  const { children } = $props();
  const prePaint = `<script>${mode.prePaint}</${'script'}>`;
</script>

<svelte:head>{@html prePaint}</svelte:head>

{@render children()}
