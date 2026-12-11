const CDN = 'https://cdn.jsdelivr.net/npm/@wllama/wllama@4.0.0/esm/';
(async () => {
  let mod;
  try { mod = await import(CDN + 'index.js'); } catch (e) { return; }
  const P = mod.Wllama && mod.Wllama.prototype;
  if (!P || P.__bbmem) return;
  P.__bbmem = true;
  const live = new Set();
  const load = P.loadModelFromUrl;
  P.loadModelFromUrl = function (url, opts) {
    live.add(this);
    const o = Object.assign({}, opts);
    if (localStorage.getItem('bbKv') === '1') {
      o.cache_type_k = 'q8_0';
      o.cache_type_v = 'q8_0';
    }
    return load.call(this, url, o);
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
  const free = () => { live.forEach(w => { try { w.exit(); } catch (e) {} }); live.clear(); };
  addEventListener('pagehide', free);
  window.BBMEM = { live, free, kv: (on) => localStorage.setItem('bbKv', on ? '1' : '0') };
})();
