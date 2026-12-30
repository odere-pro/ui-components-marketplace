import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://odere-pro.github.io',
  base: '/ui-components-marketplace',
  output: 'static',
  trailingSlash: 'always',
  build: { inlineStylesheets: 'never' },
  vite: { build: { assetsInlineLimit: 0 } },
});
