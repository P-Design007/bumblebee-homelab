const V='bb-v9';
const SHELL=['/','/web/lab.html','/web/web.js','/web/bbclient.js','/web/marked.js','/web/bg.jpg'];
self.addEventListener('install',e=>{e.waitUntil((async()=>{const c=await caches.open(V);let l=[];try{l=await (await fetch('/api/esm',{cache:'no-store'})).json()}catch(x){}
for(const u of SHELL.concat(l)){try{const r=await fetch(u,{cache:'no-store'});if(r.ok)await c.put(u,r)}catch(x){}}
self.skipWaiting()})())});
self.addEventListener('activate',e=>{e.waitUntil((async()=>{for(const k of await caches.keys())if(k!==V)await caches.delete(k);await self.clients.claim()})())});
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);
if(r.method!=='GET'||u.origin!==location.origin||u.pathname.startsWith('/api/')||u.pathname.endsWith('.gguf')||r.headers.has('range'))return;
e.respondWith((async()=>{const c=await caches.open(V);
try{const n=await fetch(r,{cache:'no-store'});if(n.status===200)c.put(r,n.clone());return n}
catch(x){const m=await c.match(r,{ignoreSearch:true});return m||new Response('Server offline und nicht im Cache',{status:503})}})())});
