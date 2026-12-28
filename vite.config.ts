// Author: Vu Le Minh
import { defineConfig } from 'vite';

export default defineConfig({
  base: './', // relative paths, so the build runs from any folder or static host
  // Named here, or the dev server would reload the page when the game first asks for them.
  optimizeDeps: { include: ['three', 'three/addons/loaders/GLTFLoader.js', 'three/addons/utils/SkeletonUtils.js', 'three/addons/libs/meshopt_decoder.module.js'] },
  build: { chunkSizeWarningLimit: 2600 },
});
