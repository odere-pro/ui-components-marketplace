<script lang="ts">
  import '@odere-pro/ui-components-kit-css/theme.css';

  const { children } = $props();
</script>

<nav aria-label="Pages"><a href="/orders/one">Order one</a> <a href="/orders/two">Order two</a></nav>
<main>{@render children()}</main>
