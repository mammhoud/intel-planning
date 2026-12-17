import { defineConfig } from 'astro/config';

/**
 * Standalone dashboard for the merged product.
 *
 * The app is static; all data is fetched from the Django API at runtime. In
 * development Vite proxies the API paths so the session cookie and CSRF token
 * stay same-origin (a direct cross-port fetch would drop them). In production
 * the reverse proxy mounts the dashboard and the API on one origin, so the
 * same relative URLs work unchanged.
 */
const BACKEND = process.env.DASHBOARD_BACKEND_URL ?? 'http://127.0.0.1:5070';

export default defineConfig({
  server: { port: 3003, host: '127.0.0.1' },
  vite: {
    server: {
      proxy: {
        '/apis': { target: BACKEND, changeOrigin: false },
        '/api': { target: BACKEND, changeOrigin: false },
        '/admin': { target: BACKEND, changeOrigin: false },
        '/media': { target: BACKEND, changeOrigin: false },
        '/static': { target: BACKEND, changeOrigin: false },
      },
    },
  },
});
