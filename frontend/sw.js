/* CuriosityEngine Service Worker - Fast PWA Startup & Static Asset Caching */

const CACHE_NAME = 'curiosity-engine-static-v17';

const PRECACHE_ASSETS = [
    '/',
    '/manifest.json',
    '/css/base.css?v=13',
    '/css/components.css?v=8',
    '/css/landing.css?v=5',
    '/css/auth.css?v=3',
    '/css/onboarding.css?v=4',
    '/css/dashboard.css?v=3',
    '/css/focus.css?v=16',
    '/css/explore.css?v=12',
    '/css/mobile.css?v=9',
    '/js/router.js?v=3',
    '/app.js?v=31',
    '/assets/apple-touch-icon.png',
    '/assets/icon-192.png',
    '/assets/icon-512.png',
    '/assets/favicon.png',
    '/assets/logo.png',
    '/i18n/pl/ui.json',
    '/i18n/en/ui.json',
];

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => cache.addAll(PRECACHE_ASSETS))
            .then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys()
            .then((keys) => Promise.all(
                keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))
            ))
            .then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', (event) => {
    const req = event.request;
    if (req.method !== 'GET') return;

    const url = new URL(req.url);
    if (url.origin !== self.location.origin) return;

    // Never intercept API or SSE live-reload/streaming requests
    if (url.pathname.startsWith('/api/')) return;

    // Navigation requests: network-first with instant offline cache fallback
    if (req.mode === 'navigate') {
        event.respondWith(
            fetch(req)
                .then((res) => {
                    if (res && res.ok) {
                        const copy = res.clone();
                        caches.open(CACHE_NAME).then((c) => c.put('/', copy));
                    }
                    return res;
                })
                .catch(() => caches.match('/'))
        );
        return;
    }

    // Static assets (CSS/JS/icons/i18n): stale-while-revalidate for instant startup
    event.respondWith(
        caches.match(req).then((cached) => {
            const networkFetch = fetch(req)
                .then((res) => {
                    if (res && res.ok && res.type === 'basic') {
                        const copy = res.clone();
                        caches.open(CACHE_NAME).then((c) => c.put(req, copy));
                    }
                    return res;
                })
                .catch(() => cached);

            return cached || networkFetch;
        })
    );
});
