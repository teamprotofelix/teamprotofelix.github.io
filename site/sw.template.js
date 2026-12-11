'use strict';
// Generated from a complete, public, immutable build snapshot.
const PREFIX = 'tpf-hq:' + self.registration.scope + ':';
const CACHE = PREFIX + @@CACHE_REVISION@@;
const PATHS = @@PRECACHE@@;
const base = new URL(self.registration.scope);
const urls = new Set(PATHS.map(p => new URL(p, base).href));
const home = new URL('index.html', base).href;
self.addEventListener('install', event => {
  // Do not auto-activate: existing tabs can continue using their complete snapshot.
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    try { await cache.addAll([...urls].map(url => new Request(url, {cache:'reload', credentials:'same-origin'}))); }
    catch (error) { await caches.delete(CACHE); throw error; }
  })());
});
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    await Promise.all((await caches.keys()).filter(key => key.startsWith(PREFIX) && key !== CACHE).map(key => caches.delete(key)));
    await self.clients.claim();
  })());
});
self.addEventListener('message', event => {
  if (event.data === 'TPF_ACTIVATE_UPDATE') event.waitUntil(self.skipWaiting());
});
self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET' || req.headers.has('range')) return;
  const u = new URL(req.url);
  if (u.origin !== base.origin) return;
  // A user-site worker has root scope. Never intercept other GitHub project sites.
  const isHome = req.mode === 'navigate' && (u.pathname === base.pathname || u.pathname === new URL(home).pathname);
  const target = isHome ? home : req.url;
  if (!urls.has(target)) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const saved = await cache.match(target);
    return saved || fetch(req); // no runtime caching of arbitrary pages or URLs
  })());
});
