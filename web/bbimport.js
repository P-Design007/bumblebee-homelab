(function () {
  var CDN = 'https://cdn.jsdelivr.net/npm/@wllama/wllama@4.0.0/esm/index.js';
  var cache = new Map();
  var rawFetch = window.fetch.bind(window);
  window.fetch = function (u, o) {
    try {
      var s = typeof u === 'string' ? u : (u && u.url) || '';
      if (s.indexOf('/api/') === 0 && !(o && o.signal)) {
        var long = s.indexOf('/api/run') === 0 || s.indexOf('/api/export') === 0;
        var c = new AbortController();
        var t = setTimeout(function () { c.abort(); }, long ? 70000 : 8000);
        return rawFetch(u, Object.assign({}, o, { signal: c.signal })).finally(function () { clearTimeout(t); });
      }
    } catch (e) {}
    return rawFetch(u, o);
  };
  function log(m) {
    try { fetch('/api/log', { method: 'POST', body: JSON.stringify({ msg: '[import] ' + m }) }).catch(function () {}); } catch (e) {}
  }
  function msg(e) { return (e && e.message) || String(e); }
  async function viaBlob(u) {
    var r = await fetch(u, { cache: 'reload' });
    var t = await r.text();
    log('fetch ' + u + ' status ' + r.status + ' type ' + (r.headers.get('content-type') || '-') + ' zeichen ' + t.length + ' anfang ' + JSON.stringify(t.slice(0, 40)));
    if (!r.ok || t.trimStart().charAt(0) === '<') throw new Error('keine JS-Datei, Status ' + r.status);
    var url = URL.createObjectURL(new Blob([t], { type: 'text/javascript' }));
    try { return await import(url); } finally { setTimeout(function () { URL.revokeObjectURL(url); }, 60000); }
  }
  var steps = [
    ['direkt', function (u) { return import(u); }],
    ['cache-bust', function (u) { return import(u + (u.indexOf('?') < 0 ? '?' : '&') + 'bb=' + Date.now()); }],
    ['blob', viaBlob]
  ];
  function load(u) {
    if (cache.has(u)) return cache.get(u);
    var p = (async function () {
      for (var i = 0; i < steps.length; i++) {
        try { var m = await steps[i][1](u); log('ok ' + u + ' via ' + steps[i][0]); return m; }
        catch (e) { log('fehler ' + u + ' via ' + steps[i][0] + ': ' + msg(e)); }
      }
      try { var c = await import(CDN); log('ok CDN'); return c; }
      catch (e) { log('fehler CDN: ' + msg(e)); }
      throw new Error('wllama nicht ladbar, Grund in HomeLab/.debug.log');
    })();
    cache.set(u, p);
    p.catch(function () { cache.delete(u); });
    return p;
  }
  window.BBIMPORT = load;
  window.addEventListener('load', function () {
    ['/web/theme.js', '/web/transform.js'].forEach(function (src) {
      var s = document.createElement('script');
      s.src = src;
      s.async = false;
      document.body.appendChild(s);
    });
  });
})();
