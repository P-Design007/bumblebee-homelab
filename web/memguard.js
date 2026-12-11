const CDN = 'https://cdn.jsdelivr.net/npm/@wllama/wllama@4.0.0/esm/';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const MB = 1048576;
const LS = localStorage;
const st = { size: 0, loaded: 0, ctx: 0, kvq: false, loading: false, inst: null, name: '' };
const num = (v) => { const n = Number(v); return Number.isFinite(n) ? n : 0; };
function kvBytes() {
  try {
    const w = st.inst;
    const meta = (w && w.getModelMetadata && w.getModelMetadata().meta) || {};
    const a = meta['general.architecture'];
    const L = num(meta[a + '.block_count']);
    const H = num(meta[a + '.attention.head_count']);
    const KV = num(meta[a + '.attention.head_count_kv']) || H;
    const E = num(meta[a + '.embedding_length']);
    const D = num(meta[a + '.attention.key_length']) || (H ? E / H : 0);
    if (!L || !KV || !D || !st.ctx) return 0;
    return 2 * L * KV * D * st.ctx * (st.kvq ? 1.0625 : 2);
  } catch (e) { return 0; }
}
function estimate() {
  const w = (st.loading ? st.loaded : st.size) / MB;
  const weights = w * 1.2;
  const kv = kvBytes() / MB;
  const base = st.inst || st.loading ? 100 : 0;
  const used = weights + kv + base;
  const limit = num(LS.getItem('bbLimit')) || 1500;
  return { used: Math.round(used), kv: Math.round(kv), weights: Math.round(weights), limit, free: Math.round(limit - used) };
}
function overlay() {
  const el = document.createElement('div');
  el.style.cssText = 'position:fixed;right:6px;top:calc(env(safe-area-inset-top) + 34px);z-index:30;font:10px/1.3 ui-monospace,Menlo,monospace;color:#fff;background:rgba(0,0,0,.72);padding:3px 7px;border-radius:6px;pointer-events:none;max-width:70vw;text-align:right';
  document.body.appendChild(el);
  const draw = () => {
    if (document.visibilityState !== 'visible') return;
    if (!st.inst && !st.loading) { el.textContent = 'RAM: kein Modell geladen'; el.style.color = '#8a8a80'; return; }
    const e = estimate();
    const p = e.used / e.limit;
    el.style.color = p < 0.6 ? '#6bff9e' : p < 0.85 ? '#ffb000' : '#ff6b5a';
    el.textContent = 'RAM ~' + e.used + ' / ' + e.limit + ' MB · frei ~' + Math.max(e.free, 0) + ' MB\nGewichte ~' + e.weights + ' · KV ' + e.kv + ' · ctx ' + st.ctx + (st.loading ? ' · lädt' : '');
    el.style.whiteSpace = 'pre';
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
  const isBig = (url) => {
    let f = '';
    try { f = decodeURIComponent(String(url)).split('/').pop(); } catch (e) { f = String(url); }
    return /(?:^|[^0-9.])(?:[2-9]|1\d)(?:\.\d)?b(?![a-z])/i.test(f);
  };
  P.loadModelFromUrl = async function (url, opts) {
    live.add(this);
    const o = Object.assign({}, opts);
    if (LS.getItem('bbKv') === '1') {
      o.cache_type_k = 'q8_0';
      o.cache_type_v = 'q8_0';
    }
    let crashes = num(LS.getItem('bbCrash'));
    if (LS.getItem('bbLoading')) {
      crashes += 1;
      LS.setItem('bbCrash', String(crashes));
      const last = num(LS.getItem('bbLastEst'));
      if (last) LS.setItem('bbLimit', String(Math.round(last * 0.9)));
    }
    const big = isBig(url);
    if (big) {
      const cap = 1024 >> Math.min(crashes, 2);
      o.n_ctx = Math.min(o.n_ctx || 1024, cap);
      o.n_batch = Math.min(o.n_batch || 64, 64);
      if (crashes > 0) await sleep(4000);
    }
    st.size = 0; st.loaded = 0; st.inst = null; st.loading = true;
    st.ctx = o.n_ctx || 1024; st.kvq = o.cache_type_k === 'q8_0';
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
      LS.removeItem('bbCrash');
      LS.setItem('bbLastEst', String(estimate().used));
      return r;
    } finally {
      st.loading = false;
      LS.removeItem('bbLoading');
    }
  };
  const unload = P.unload;
  if (unload) {
    P.unload = async function () {
      try { return await unload.apply(this, arguments); }
      finally {
        try { await this.exit(); } catch (e) {}
        live.delete(this);
        if (st.inst === this) { st.inst = null; st.size = 0; }
      }
    };
  }
  const free = () => { live.forEach((w) => { try { w.exit(); } catch (e) {} }); live.clear(); };
  addEventListener('pagehide', free);
  window.BBMEM = {
    live, free, isBig, estimate,
    kv: (on) => LS.setItem('bbKv', on ? '1' : '0'),
    limit: (mb) => LS.setItem('bbLimit', String(mb)),
    crashes: () => num(LS.getItem('bbCrash')),
  };
})();
if (document.body) overlay(); else addEventListener('DOMContentLoaded', overlay);
