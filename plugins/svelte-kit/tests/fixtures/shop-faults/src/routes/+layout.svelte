<script lang="ts">
  import '@odere-pro/ui-components-kit-css/theme.css';
  import '../styles/theme.css';
  import ModeSwitch from '@odere-pro/ui-components-kit-svelte/ModeSwitch.svelte';

  const { children } = $props();
</script>

<ModeSwitch
  dark="Dark"
  light="Light"
  toDark="Switch to dark mode"
  toLight="Switch to light mode"
/>
<main>{@render children()}</main>
