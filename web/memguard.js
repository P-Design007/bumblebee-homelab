const CDN = 'https://cdn.jsdelivr.net/npm/@wllama/wllama@4.0.0/esm/';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const MB = 1048576;
const LS = localStorage;
const BASE = 100;
const MAXLIMIT = 4000;
const HW = { chip: 'A15', perf: 2, eff: 4, ramMB: 5530 };
const st = { size: 0, loaded: 0, ctx: 0, kvq: false, loading: false, inst: null, note: '' };
const num = (v) => { const n = Number(v); return Number.isFinite(n) ? n : 0; };
const fileOf = (url) => { try { return decodeURIComponent(String(url)).split('/').pop(); } catch (e) { return String(url); } };
const limitMB = () => Math.max(3000, num(LS.getItem('bbLimit')) || 3600);
const isolated = () => typeof crossOriginIsolated !== 'undefined' && crossOriginIsolated === true;
let lock = null;
let lockTimer = 0;
async function wake() {
  try {
    if (navigator.wakeLock && document.visibilityState === 'visible' && !lock) {
      lock = await navigator.wakeLock.request('screen');
      lock.addEventListener('release', () => { lock = null; });
    }
  } catch (e) { lock = null; }
}
function unwake() { try { if (lock) lock.release(); } catch (e) {} lock = null; clearTimeout(lockTimer); }
function keepAwake(ms) { wake(); clearTimeout(lockTimer); lockTimer = setTimeout(unwake, ms); }
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && (st.loading || lockTimer)) wake(); });
addEventListener('click', () => { try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {}); } catch (e) {} }, { once: true });
function metaKv(w) {
  try {
    const meta = (w && w.getModelMetadata && w.getModelMetadata().meta) || {};
    const a = meta['general.architecture'];
    const L = num(meta[a + '.block_count']);
    const H = num(meta[a + '.attention.head_count']);
    const KV = num(meta[a + '.attention.head_count_kv']) || H;
    const E = num(meta[a + '.embedding_length']);
    const D = num(meta[a + '.attention.key_length']) || (H ? E / H : 0);
    return L && KV && D ? 2 * L * KV * D : 0;
  } catch (e) { return 0; }
}
function kvBytes() {
  const perTok = metaKv(st.inst) * (st.kvq ? 1.0625 / 2 : 1);
  return perTok * st.ctx;
}
function estimate() {
  const weights = ((st.loading ? st.loaded : st.size) / MB) * 1.2;
  const kv = kvBytes() / MB;
  const used = weights + kv + (st.inst || st.loading ? BASE : 0);
  const limit = limitMB();
  return { used: Math.round(used), kv: Math.round(kv), weights: Math.round(weights), limit, free: Math.round(limit - used) };
}
async function probeSize(url) {
  const f = fileOf(url);
  const known = num(LS.getItem('bbSize:' + f));
  if (known) return known;
  try {
    const c = new AbortController();
    const t = setTimeout(() => c.abort(), 4000);
    const r = await fetch(url, { method: 'HEAD', signal: c.signal });
    clearTimeout(t);
    const n = num(r.headers.get('content-length'));
    if (n) return n;
  } catch (e) {}
  const m = f.match(/(\d+(?:\.\d+)?)\s*b(?![a-z])/i);
  return m ? Number(m[1]) * 0.68 * 1024 * MB : 0;
}
function plan(size, requested, kvq, file) {
  const weights = (size / MB) * 1.2;
  const known = num(LS.getItem('bbKvTok:' + file));
  const perTok = (known || Math.max(24576, (size / 1e9) * 40000)) * (kvq ? 1.0625 / 2 : 1);
  const budget = limitMB() * 0.85 - BASE - weights;
  let fit = Math.floor((budget * MB) / perTok);
  let ctx = 256;
  for (let c = 8192; c >= 256; c >>= 1) { if (c <= fit) { ctx = c; break; } }
  const ok = fit >= 256;
  if (!ok) ctx = 512;
  return { ctx: Math.min(ctx, requested), ok, fit, weights };
}
function overlay() {
  const el = document.createElement('div');
  el.style.cssText = 'position:fixed;right:6px;top:calc(env(safe-area-inset-top) + 34px);z-index:30;font:10px/1.3 ui-monospace,Menlo,monospace;color:#fff;background:rgba(0,0,0,.72);padding:3px 7px;border-radius:6px;pointer-events:none;max-width:75vw;text-align:right;white-space:pre';
  document.body.appendChild(el);
  const hw = HW.chip + ' ' + HW.perf + 'P+' + HW.eff + 'E · ' + (isolated() ? 'Threads an' : '1 Thread');
  const draw = () => {
    if (document.visibilityState !== 'visible') return;
    if (!st.inst && !st.loading) { el.textContent = 'RAM-Autopilot bereit · Limit ' + limitMB() + ' MB\n' + hw; el.style.color = '#8a8a80'; return; }
    const e = estimate();
    const p = e.used / e.limit;
    el.style.color = p < 0.6 ? '#6bff9e' : p < 0.85 ? '#ffb000' : '#ff6b5a';
    el.textContent = 'RAM ~' + e.used + ' / ' + e.limit + ' MB · frei ~' + Math.max(e.free, 0) + ' MB\nGewichte ~' + e.weights + ' · KV ' + e.kv + ' · ctx ' + st.ctx + (st.loading ? ' · lädt' : '') + (st.note ? '\n' + st.note : '') + '\n' + hw;
  };
  setInterval(draw, 1500);
  draw();
}
(async () => {
  let mod;
  try { mod = await import(CDN + 'index.js'); } catch (e) { return; }
  const P = mod.Wllama && mod.Wllama.prototype;
  if (!P || P.__bbmem) return;
  P.__bbmem = true;
  const live = new Set();
  const load = P.loadModelFromUrl;
  P.loadModelFromUrl = async function (url, opts) {
    keepAwake(600000);
    let freed = false;
    for (const w of [...live]) { if (w !== this) { try { await w.exit(); freed = true; } catch (e) {} live.delete(w); } }
    live.add(this);
    const o = Object.assign({}, opts);
    const file = fileOf(url);
    if (LS.getItem('bbKv') === '1') { o.cache_type_k = 'q8_0'; o.cache_type_v = 'q8_0'; }
    const kvq = o.cache_type_k === 'q8_0';
    let crashes = num(LS.getItem('bbCrash'));
    if (LS.getItem('bbLoading')) {
      crashes += 1;
      LS.setItem('bbCrash', String(crashes));
      const last = num(LS.getItem('bbLastEst'));
      if (last) LS.setItem('bbLimit', String(Math.max(3000, Math.round(last * 0.9))));
    }
    st.loading = true; st.inst = null; st.size = 0; st.loaded = 0; st.note = 'Autopilot plant ...';
    const size = await probeSize(url);
    const req = o.n_ctx || 2048;
    const pl = size ? plan(size, req, kvq, file) : { ctx: Math.min(req, 1024), ok: true, fit: 0, weights: 0 };
    let ctx = pl.ctx >> Math.min(crashes, 2);
    ctx = Math.max(256, ctx);
    o.n_ctx = ctx;
    const heavy = size > 0 && pl.weights + BASE > limitMB() * 0.5;
    o.n_batch = Math.min(o.n_batch || 128, heavy ? 64 : 128);
    if (heavy) {
      o.n_ubatch = Math.min(o.n_ubatch || 64, 64);
      o.n_gpu_layers = 0;
    }
    if (isolated() && !o.n_threads) o.n_threads = num(LS.getItem('bbThreads')) || HW.perf;
    st.ctx = ctx; st.kvq = kvq; st.size = size;
    st.note = 'Auto: ctx ' + req + '→' + ctx + (heavy ? ' · CPU-Sparmodus' : '') + (crashes ? ' (Absturz ' + crashes + 'x)' : '') + (pl.ok ? '' : ' · Ausreizen');
    if (freed) await sleep(1500);
    if (crashes > 0) await sleep(4000);
    const pcb = o.progressCallback;
    o.progressCallback = (p) => {
      if (p && p.total) { st.size = p.total; st.loaded = p.loaded; }
      LS.setItem('bbLastEst', String(estimate().used));
      if (pcb) pcb(p);
    };
    LS.setItem('bbLoading', '1');
    try {
      const r = await load.call(this, url, o);
      st.inst = this; st.loaded = st.size;
      const e = estimate();
      LS.removeItem('bbCrash');
      LS.setItem('bbLastEst', String(e.used));
      if (st.size) LS.setItem('bbSize:' + file, String(st.size));
      const pt = metaKv(this);
      if (pt) LS.setItem('bbKvTok:' + file, String(pt));
      const lim = limitMB();
      if (e.used > lim * 0.85) LS.setItem('bbLimit', String(Math.min(MAXLIMIT, Math.ceil(e.used / 0.85))));
      else if (e.used >= lim * 0.7 && lim < MAXLIMIT) LS.setItem('bbLimit', String(Math.min(MAXLIMIT, Math.round(lim * 1.08))));
      return r;
    } finally {
      st.loading = false;
      LS.removeItem('bbLoading');
      keepAwake(30000);
    }
  };
  for (const name of ['createChatCompletion', 'createCompletion']) {
    const f = P[name];
    if (typeof f === 'function') {
      P[name] = function () { keepAwake(120000); return f.apply(this, arguments); };
    }
  }
  const unload = P.unload;
  if (unload) {
    P.unload = async function () {
      try { return await unload.apply(this, arguments); }
      finally {
        try { await this.exit(); } catch (e) {}
        live.delete(this);
        if (st.inst === this) { st.inst = null; st.size = 0; st.note = ''; }
      }
    };
  }
  const free = () => { live.forEach((w) => { try { w.exit(); } catch (e) {} }); live.clear(); unwake(); };
  addEventListener('pagehide', free);
  window.BBMEM = {
    live, free, estimate, plan, HW,
    kv: (on) => LS.setItem('bbKv', on ? '1' : '0'),
    limit: (mb) => LS.setItem('bbLimit', String(mb)),
    threads: (n) => LS.setItem('bbThreads', String(n)),
    crashes: () => num(LS.getItem('bbCrash')),
    isolated,
  };
})();
if (document.body) overlay(); else addEventListener('DOMContentLoaded', overlay);
