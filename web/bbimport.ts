declare global {
  interface Window { BBIMPORT: (url: string) => Promise<any>; }
}
const CDN = 'https://cdn.jsdelivr.net/npm/@wllama/wllama@4.0.0/esm/index.js';
const cache = new Map<string, Promise<any>>();
function log(m: string): void {
  try { fetch('/api/log', { method: 'POST', body: JSON.stringify({ msg: '[import] ' + m }) }).catch(() => {}); } catch (e) {}
}
const msg = (e: unknown): string => (e as Error)?.message ?? String(e);
async function viaBlob(u: string): Promise<any> {
  const r = await fetch(u, { cache: 'reload' });
  const t = await r.text();
  log(`fetch ${u} status ${r.status} type ${r.headers.get('content-type') ?? '-'} zeichen ${t.length} anfang ${JSON.stringify(t.slice(0, 40))}`);
  if (!r.ok || t.trimStart().charAt(0) === '<') throw new Error('keine JS-Datei, Status ' + r.status);
  const url = URL.createObjectURL(new Blob([t], { type: 'text/javascript' }));
  try { return await import(/* @vite-ignore */ url); } finally { setTimeout(() => URL.revokeObjectURL(url), 60000); }
}
const steps: Array<[string, (u: string) => Promise<any>]> = [
  ['direkt', (u) => import(/* @vite-ignore */ u)],
  ['cache-bust', (u) => import(/* @vite-ignore */ u + (u.includes('?') ? '&' : '?') + 'bb=' + Date.now())],
  ['blob', viaBlob],
];
function load(u: string): Promise<any> {
  const hit = cache.get(u);
  if (hit) return hit;
  const p = (async () => {
    for (const [name, fn] of steps) {
      try { const m = await fn(u); log(`ok ${u} via ${name}`); return m; }
      catch (e) { log(`fehler ${u} via ${name}: ${msg(e)}`); }
    }
    try { const c = await import(/* @vite-ignore */ CDN); log('ok CDN'); return c; }
    catch (e) { log('fehler CDN: ' + msg(e)); }
    throw new Error('wllama nicht ladbar, Grund in HomeLab/.debug.log');
  })();
  cache.set(u, p);
  p.catch(() => cache.delete(u));
  return p;
}
window.BBIMPORT = load;
export {};
