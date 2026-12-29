---
description: "A browser test of a page, for the skill svelte-test."
tags: [example, svelte-kit]
timestamp: 2026-12-25T13:30:00Z
---

# Example: a browser test of a page

This is `tests/fixtures/shop-clean/tests/orders.spec.ts` of the plugin. A test compares the 2.

```ts
import { createRequire } from 'node:module';
import { expect, test, type Page } from '@playwright/test';

const axe = createRequire(import.meta.url).resolve('axe-core');
const ground = (page: Page) => () =>
  page.evaluate(() => getComputedStyle(document.documentElement).backgroundColor);

test.use({ contextOptions: { reducedMotion: 'reduce' } });
test.beforeEach(({ page }) => page.goto('/'));

test('shows the orders in a named table', async ({ page }) => {
  await expect(page.getByRole('heading', { level: 1, name: 'Open orders' })).toBeVisible();
  const table = page.getByRole('table', { name: 'Open orders' });
  await expect(table.getByRole('row')).toHaveCount(3);
});

test('the keyboard reaches the content and the main action', async ({ page }) => {
  await page.keyboard.press('Tab');
  await expect(page.getByRole('link', { name: 'Skip to the content' })).toBeFocused();
  await page.keyboard.press('Enter');
  await page.keyboard.press('Tab');
  await expect(page.getByRole('button', { name: 'Add an order' })).toBeFocused();
});

for (const colorScheme of ['dark', 'light'] as const) {
  test.describe(`with the system in the ${colorScheme} mode`, () => {
    test.use({ colorScheme });

    test('has no accessibility fault', async ({ page }) => {
      await page.addScriptTag({ path: axe });
      const faults = await page.evaluate(async () => {
        const { violations } = await (globalThis as any).axe.run();
        return violations.map(({ id, nodes }: any) => `${id}: ${nodes[0].target}`);
      });
      expect(faults).toEqual([]);
    });

    test('the switch changes the mode and the next visit keeps it', async ({ page }) => {
      const before = await ground(page)();
      const dark = page.getByRole('button', { name: 'Dark mode' });
      await expect(dark).toHaveAttribute('aria-pressed', String(colorScheme === 'dark'));
      await dark.press('Enter');
      await expect(dark).toHaveAttribute('aria-pressed', String(colorScheme === 'light'));
      await expect.poll(ground(page)).not.toBe(before);
      const after = await ground(page)();
      await page.reload();
      await expect.poll(ground(page)).toBe(after);
    });
  });
}

for (const width of [390, 320]) {
  test.describe(`at ${width} px`, () => {
    test.use({ viewport: { width, height: 800 } });

    test('has no sideways scroll', async ({ page }) => {
      const extra = await page.evaluate(() => {
        const { scrollWidth, clientWidth } = document.documentElement;
        return scrollWidth - clientWidth;
      });
      expect(extra).toBeLessThanOrEqual(0);
    });
  });
}
```
