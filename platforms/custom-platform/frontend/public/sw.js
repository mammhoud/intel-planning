// Service Worker — Custom Platforms Landing
//
// Offline-first shell cache for the Astro road. Core pages and static assets
// are cached on install so the site loads (and keeps rendering) when the
// network is down or slow. Dynamic API calls (/apis/*, /fragment/*) are
// network-first: stale content is acceptable, but the browser always tries
// to refresh from the backend when online.
//
// Cache versions — bump CACHE_NAME when any asset below changes so the old
// cache is purged on the next activation.
const CACHE_NAME = 'custom-platform-v1';
const SHELL_URLS = [
  '/',
  '/about/',
  '/about/services/',
  '/about/team/',
  '/about/startup/',
  '/about/founder/',
  '/blog/',
  '/contact/',
  '/features/',
  '/pricing/',
  '/products/',
  '/shop/',
  '/webinars/',
  '/favicon.svg',
  '/static/css/fusion.css',
  '/static/branding/logo-1-enhanced.svg',
];

// Install — populate the shell cache.
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(SHELL_URLS)).catch((err) => {
      console.warn('[SW] install cache failed', err);
    }),
  );
  self.skipWaiting();
});

// Activate — prune stale caches and take control immediately.
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((names) =>
      Promise.all(
        names.filter((name) => name !== CACHE_NAME).map((name) => caches.delete(name)),
      ),
    ),
  );
  self.clients.claim();
});

// Fetch — cache-first for shell, network-first for API calls.
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);

  // HTML shell — cache first, fall back to network.
  if (request.mode === 'navigate') {
    event.respondWith(
      caches.match(request).then((cached) => cached || fetch(request)),
    );
    return;
  }

  // Same-origin static assets — cache first.
  if (url.origin === self.location.origin && request.destination) {
    event.respondWith(
      caches.match(request).then((cached) => {
        if (cached) return cached;
        return fetch(request).then((response) => {
          // Only cache successful GET responses.
          if (response.ok && request.method === 'GET') {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
          }
          return response;
        });
      }),
    );
    return;
  }

  // Cross-origin / API / everything else — network first.
  event.respondWith(fetch(request));
});
