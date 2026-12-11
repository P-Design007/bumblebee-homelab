const V='bb-v11';
const SHELL=['/','/web/lokal.html','/web/lab.html','/web/bbimport.js','/web/memguard.js','/web/theme.js','/web/transform.js','/manifest.webmanifest','/web/icon-180.png','/web/icon-512.png'];
function fetchT(r,ms){
  const c=new AbortController();const t=setTimeout(()=>c.abort(),ms);
  return fetch(r,{cache:'no-store',signal:c.signal}).finally(()=>clearTimeout(t));
}
self.addEventListener('install',e=>{e.waitUntil((async()=>{
  const c=await caches.open(V);let l=[];
  try{l=await (await fetchT('/api/esm',3000)).json()}catch(x){}
  for(const u of SHELL.concat(l)){try{const r=await fetchT(u,8000);if(r.ok)await c.put(u,r)}catch(x){}}
  self.skipWaiting();
})())});
self.addEventListener('activate',e=>{e.waitUntil((async()=>{
  for(const k of await caches.keys())if(k!==V)await caches.delete(k);
  await self.clients.claim();
})())});
self.addEventListener('fetch',e=>{
  const r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||u.origin!==location.origin||u.pathname.startsWith('/api/')||u.pathname.endsWith('.gguf')||r.headers.has('range'))return;
  e.respondWith((async()=>{
    const c=await caches.open(V);
    const hit=await c.match(r,{ignoreSearch:true});
    const net=fetchT(r,3000).then(n=>{if(n.status===200)c.put(r,n.clone());return n});
    if(hit){e.waitUntil(net.catch(()=>{}));return hit}
    try{return await net}catch(x){return new Response('Server nicht erreichbar und Seite nicht im Cache. In a-Shell: python3 bb.py',{status:503})}
  })());
});
