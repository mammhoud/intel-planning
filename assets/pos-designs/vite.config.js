import { defineConfig } from 'vite';
import tailwindcss from '@tailwindcss/vite';

/**
 * Vite configuration for the Structa POS demo.
 * Tailwind CSS v4 is compiled through its official Vite plugin.
 */
export default defineConfig({
  plugins: [tailwindcss()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
  },
  build: {
    outDir: 'dist',
    emptyOutDir: true,
  },
});
