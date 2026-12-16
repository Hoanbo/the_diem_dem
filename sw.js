const CACHE_VERSION = 'kiemdem-2.1.2-1';
const ASSETS = [
  './',
  './index.html',
  './index.css',
  './manifest.json',
  './js/core.js',
  './js/app.js',
  './js/store.js',
  './js/api.js',
  './js/ui.js',
  './js/views/home.js',
  './js/views/list.js',
  './js/views/tag.js',
  './js/views/dash.js',
  './js/vendor/html5-qrcode.min.js',
  './js/vendor/xlsx.full.min.js'
];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(
    caches.open(CACHE_VERSION).then(c =>
      Promise.allSettled(ASSETS.map(a => c.add(a).catch(() => null)))
    )
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(ks => Promise.all(ks.filter(k => k !== CACHE_VERSION).map(k => caches.delete(k))))
      .then(() => clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const r = e.request;
  const u = new URL(r.url);
  // Không bao giờ cache POST, API Apps Script hoặc request khác origin
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith(
    fetch(r).then(res => {
      if (res && res.ok) {
        const cp = res.clone();
        caches.open(CACHE_VERSION).then(c => c.put(r, cp));
      }
      return res;
    }).catch(() => caches.match(r, { ignoreSearch: true }).then(m => m || caches.match('./index.html')))
  );
});
