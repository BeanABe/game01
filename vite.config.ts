// Author: Vu Le Minh
import { defineConfig } from 'vite';

export default defineConfig({
  base: './', // relative paths, so the build runs from any folder or static host
  build: { chunkSizeWarningLimit: 2000 },
});
