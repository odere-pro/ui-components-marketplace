<script lang="ts">
  import '@odere-pro/ui-components-kit-css/theme.css';
  import '../styles/theme.css';
  import ModeSwitch from '@odere-pro/ui-components-kit-svelte/ModeSwitch.svelte';

  const { children } = $props();
</script>

<ModeSwitch label="Dark mode" />
<main>{@render children()}</main>
