const CDN = 'https://cdn.jsdelivr.net/npm/@wllama/wllama@4.0.0/esm/';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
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
    if (localStorage.getItem('bbKv') === '1') {
      o.cache_type_k = 'q8_0';
      o.cache_type_v = 'q8_0';
    }
    let crashes = Number(localStorage.getItem('bbCrash') || 0);
    if (localStorage.getItem('bbLoading')) {
      crashes += 1;
      localStorage.setItem('bbCrash', String(crashes));
    }
    const big = isBig(url);
    if (big) {
      const cap = 1024 >> Math.min(crashes, 2);
      o.n_ctx = Math.min(o.n_ctx || 1024, cap);
      o.n_batch = Math.min(o.n_batch || 64, 64);
      if (crashes > 0) await sleep(4000);
    }
    localStorage.setItem('bbLoading', '1');
    try {
      const r = await load.call(this, url, o);
      localStorage.removeItem('bbCrash');
      return r;
    } finally {
      localStorage.removeItem('bbLoading');
    }
  };
  const unload = P.unload;
  if (unload) {
    P.unload = async function () {
      try { return await unload.apply(this, arguments); }
      finally {
        try { await this.exit(); } catch (e) {}
        live.delete(this);
      }
    };
  }
  const free = () => { live.forEach((w) => { try { w.exit(); } catch (e) {} }); live.clear(); };
  addEventListener('pagehide', free);
  window.BBMEM = {
    live, free, isBig,
    kv: (on) => localStorage.setItem('bbKv', on ? '1' : '0'),
    crashes: () => Number(localStorage.getItem('bbCrash') || 0),
  };
})();
