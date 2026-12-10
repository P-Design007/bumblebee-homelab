const C='bb-v1';
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(['./','./index.html','./manifest.webmanifest'])).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin&&u.hostname!=='cdn.jsdelivr.net')return;
e.respondWith(caches.match(r).then(h=>{const n=fetch(r).then(x=>{if(x.ok&&x.status===200){const k=x.clone();caches.open(C).then(c=>c.put(r,k)).catch(()=>{})}return x}).catch(()=>h);return h||n}))});
