<script lang="ts">
  import DataTable from '@odere-pro/ui-components-kit-svelte/DataTable.svelte';
  import Section from '@odere-pro/ui-components-kit-svelte/Section.svelte';

  const orders = [
    ['order-1', 'Harbour', 'Pass', '12', '2026-12-28', 'Mira Holm'],
    ['order-2', 'Station', 'Fail', '31', '2026-12-29', 'Jon Alvarez'],
  ];
  const head = 'order,store,result,minutes,delivery date,responsible person';
  const csv = [head, ...orders.map((row) => row.join(','))].join('\n');
</script>

<div class="blocks">
  <Section id="week" title="This week">
    <DataTable caption="Orders of this week" {csv} />
  </Section>
</div>

<style>
  .blocks {
    display: grid;
    gap: var(--ui-space-7);
  }
</style>
