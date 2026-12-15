const C = 'kiemdem-2.0.0';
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
  './js/views/dash.js'
];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(C).then(c => c.addAll(ASSETS)));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => clients.claim()));
});

self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || (u.origin !== location.origin && !u.host.includes('jsdelivr') && !u.host.includes('tailwindcss'))) return;
  e.respondWith(
    fetch(r).then(res => {
      const cp = res.clone();
      caches.open(C).then(c => c.put(r, cp));
      return res;
    }).catch(() => caches.match(r, { ignoreSearch: true }).then(m => m || caches.match('./index.html')))
  );
});
