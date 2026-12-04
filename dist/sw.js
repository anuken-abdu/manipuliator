/* Service worker manipuliator.kz: приложение открывается быстро и без интернета. */
const VER = "m-a601dfe797";
const PRECACHE = ["/", "/offline/", "/kontakty/", "/uslugi/", "/ceny/", "/assets/app.js?v=38cd99c0", "/assets/logo.webp", "/assets/icon-192.png", "/assets/fonts/unbounded-cyrillic-700-normal.woff2", "/assets/fonts/onest-cyrillic-400-normal.woff2", "/assets/fonts/onest-cyrillic-600-normal.woff2"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(VER).then(c => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VER).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET") return;
  const u = new URL(r.url);
  if (u.origin !== location.origin || u.pathname.startsWith("/api/")) return;
  // страницы: сначала сеть, без сети — из кэша или офлайн-страница
  if (r.mode === "navigate") {
    e.respondWith(fetch(r).then(res => { const cp = res.clone(); caches.open(VER).then(c => c.put(r, cp)); return res; })
      .catch(() => caches.match(r).then(m => m || caches.match("/offline/"))));
    return;
  }
  // шрифты, фото, скрипт: сначала кэш
  if (u.pathname.startsWith("/assets/") || u.pathname === "/kb.json") {
    e.respondWith(caches.match(r).then(m => m || fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(VER).then(c => c.put(r, cp)); } return res; })));
  }
});
