import { defineConfig } from 'astro/config';

export default defineConfig({
  base: '/orders',
  build: { inlineStylesheets: 'never' },
  vite: { build: { assetsInlineLimit: 0 } },
});
