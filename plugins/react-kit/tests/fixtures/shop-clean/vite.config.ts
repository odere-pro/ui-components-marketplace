import { mode } from '@odere-pro/ui-components-kit-core';
import react from '@vitejs/plugin-react';
import { defineConfig, type Plugin } from 'vite';

const savedMode: Plugin = {
  name: 'saved-mode',
  transformIndexHtml: () => [{ tag: 'script', children: mode.prePaint, injectTo: 'head-prepend' }],
};

export default defineConfig({ plugins: [react(), savedMode] });
