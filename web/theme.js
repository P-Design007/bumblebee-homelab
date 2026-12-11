(function () {
  if (!document.getElementById('keys') || !document.getElementById('chips') || window.BBTHEME) return;
  try { if (localStorage.getItem('bl_theme') === '0') return; } catch (e) {}
  var I = {
    mic: '<path d="M9 4a3 3 0 0 1 6 0v6a3 3 0 0 1-6 0z"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3M9 21h6"/>',
    chat: '<path d="M3 4h12v9H8l-4 3v-3H3z"/><path d="M17 9h4v8h-2v3l-3-3h-5v-2"/>',
    chip: '<rect x="6" y="6" width="12" height="12" rx="1"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    wave: '<path d="M4 10v4M8 6v12M12 3v18M16 7v10M20 10v4"/>',
    sliders: '<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>',
    doc: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    into: '<path d="M4 4h16v11H9l-5 4z"/><path d="M8 9.5h6M12 7l2.5 2.5L12 12"/>',
    share: '<path d="M12 15V3M8 7l4-4 4 4"/><path d="M6 11H5v10h14V11h-1"/>',
    trash: '<path d="M4 7h16M10 7V4h4v3M6 7l1 14h10l1-14M10 11v6M14 11v6"/>',
    copy: '<rect x="8" y="8" width="12" height="12"/><path d="M16 8V4H4v12h4"/>'
  };
  var BY_ID = { kdik: 'mic', kges: 'chat', kmod: 'chip', kmem: 'wave', kmeh: 'sliders' };
  var BY_TXT = { 'TEXT': 'doc', 'AN CHAT': 'into', 'TEILEN': 'share', 'LÖSCHEN': 'trash', 'KOPIEREN': 'copy' };
  function svg(k) { return '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">' + I[k] + '</svg>'; }
  function face(extra) {
    return '<svg viewBox="0 0 100 100" ' + (extra || '') + ' aria-hidden="true"><rect width="100" height="100" fill="#0b0d12"/>' +
      '<path d="M18 40 8 16 24 24 30 8h40l6 16 16-8-10 24-4 26-14 24H36L22 66z" fill="#ffc400" stroke="#000" stroke-width="2.5" stroke-linejoin="round"/>' +
      '<path d="M45 8h10v24H45z" fill="#0b0d12"/>' +
      '<path d="M24 42l14-8h24l14 8-4 16-12-4H40l-12 4z" fill="#0b0d12"/>' +
      '<rect class="eye" x="31" y="43" width="15" height="7" rx="1"/><rect class="eye" x="54" y="43" width="15" height="7" rx="1"/>' +
      '<path d="M36 68h28l-6 18H42z" fill="#7a8494" stroke="#000" stroke-width="2"/><path d="M44 74h12M44 79h12" stroke="#000" stroke-width="2"/></svg>';
  }
  var css =
    '.eye{fill:#35e6ff;filter:drop-shadow(0 0 3px #35e6ff)}' +
    '#bgbot{position:fixed;inset:0;z-index:-1;display:grid;place-items:center;pointer-events:none;opacity:.13}' +
    '#bgbot svg{width:min(94vw,520px);height:auto;clip-path:polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%);-webkit-clip-path:polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%)}' +
    '#bgbot .eye{animation:bbeye 4.2s ease-in-out infinite}@keyframes bbeye{0%,100%{opacity:.6}50%{opacity:1}}' +
    '@media (prefers-reduced-motion:reduce){#bgbot .eye{animation:none}}' +
    '.emb{width:46px;height:46px}.emb::after{display:none}' +
    '.emb svg{width:calc(100% - 6px);height:calc(100% - 6px);display:block;clip-path:polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%);-webkit-clip-path:polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%)}' +
    '.a{background:rgba(12,17,27,.82)}.t,.o{background:rgba(12,17,27,.8)}.e{background:rgba(28,11,13,.88)}.memo{background:rgba(18,26,41,.9)}' +
    '.u{background:linear-gradient(90deg,rgba(36,28,0,.9),rgba(12,17,27,.82) 70%)}' +
    'button .ic{width:20px;height:20px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;flex:none}' +
    '#keys button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-width:78px;min-height:58px;padding:6px 12px;font-size:11px}' +
    '.memo .mb button,pre button{display:inline-flex;align-items:center;gap:6px}' +
    '.memo .mb button .ic,pre button .ic{width:16px;height:16px}' +
    '.memo .mb button.del{color:#ff4040}.memo .mb button.del:active{color:#000}' +
    '.micw{display:flex;flex-direction:column;align-items:center;gap:2px;flex:none}' +
    '.micw span{font:700 9px ui-monospace,"SF Mono",Menlo,monospace;letter-spacing:.16em;color:#ffc400}';
  var st = document.createElement('style');
  st.textContent = css;
  document.head.appendChild(st);
  var emb = document.querySelector('.emb');
  if (emb) emb.innerHTML = face('');
  var bg = document.createElement('div');
  bg.id = 'bgbot';
  bg.innerHTML = face('');
  document.body.appendChild(bg);
  function dress(b, k) {
    if (!b || b.getAttribute('data-ic') || !I[k]) return;
    var t = b.textContent;
    b.setAttribute('data-ic', k);
    b.innerHTML = svg(k) + '<span>' + t + '</span>';
    if (k === 'trash') b.classList.add('del');
  }
  Object.keys(BY_ID).forEach(function (id) { dress(document.getElementById(id), BY_ID[id]); });
  var mic = document.getElementById('mic'), f = document.getElementById('f');
  if (mic && f && !document.querySelector('.micw')) {
    var w = document.createElement('div'), cap = document.createElement('span');
    w.className = 'micw'; cap.textContent = 'MEMO';
    f.insertBefore(w, mic); w.appendChild(mic); w.appendChild(cap);
  }
  function scan() {
    var bs = document.querySelectorAll('#out .memo .mb button:not([data-ic]), #out pre button:not([data-ic])');
    for (var i = 0; i < bs.length; i++) dress(bs[i], BY_TXT[bs[i].textContent.trim()]);
  }
  new MutationObserver(scan).observe(document.getElementById('out'), { childList: true, subtree: true });
  scan();
  window.BBTHEME = { version: 2, icons: I, face: face };
})();

/* ===== Lebendiger Bumblebee-Hintergrund. Bild: web/bumblebee.jpg. Abschalten: localStorage bl_3d = 0 ===== */
(function () {
  if (window.BB3D || !document.getElementById('out')) return;
  try { if (localStorage.getItem('bl_3d') === '0') return; } catch (e) {}
  var img = new Image(), cv, cx, off, W, H, s0, running = false, last = 0, tx = 0, ty = 0, px = 0, py = 0, sp = [], t0 = performance.now();
  var EYES = [[290, 447, 1], [607, 418, 1.15]];
  var reduce = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var dim = 0.5; try { dim = parseFloat(localStorage.getItem('bl_3d_dim')) || 0.5; } catch (e) {}
  img.onload = init; img.onerror = function () {}; img.src = '/web/bumblebee.jpg';
  function init() {
    var iw = img.naturalWidth, ih = img.naturalHeight;
    off = document.createElement('canvas'); off.width = iw; off.height = ih;
    var o = off.getContext('2d');
    o.drawImage(img, 0, 0);
    o.globalCompositeOperation = 'destination-in';
    var g = o.createRadialGradient(iw * .5, ih * .45, iw * .12, iw * .5, ih * .45, iw * .55);
    g.addColorStop(0, '#000'); g.addColorStop(.6, '#000'); g.addColorStop(1, 'rgba(0,0,0,0)');
    o.fillStyle = g; o.fillRect(0, 0, iw, ih);
    var st = document.createElement('style');
    st.textContent = '#bb3d{position:fixed;left:0;top:0;width:100vw;height:100dvh;z-index:0;pointer-events:none}' +
      'header,#out,#dock{position:relative;z-index:2}' +
      '.u,.a,.t,.o,.e,.memo{-webkit-backdrop-filter:blur(8px) saturate(1.25);backdrop-filter:blur(8px) saturate(1.25)}' +
      '.a{background:rgba(12,17,27,.62)}.t,.o{background:rgba(12,17,27,.6)}.memo{background:rgba(18,26,41,.72)}' +
      '.u{background:linear-gradient(90deg,rgba(36,28,0,.78),rgba(12,17,27,.6) 70%)}' +
      '.chip{-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}';
    document.head.appendChild(st);
    cv = document.createElement('canvas'); cv.id = 'bb3d'; cv.setAttribute('aria-hidden', 'true');
    document.body.insertBefore(cv, document.body.firstChild);
    cx = cv.getContext('2d');
    var old = document.getElementById('bgbot'); if (old) old.style.display = 'none';
    size();
    window.addEventListener('resize', size);
    window.addEventListener('pointermove', function (e) { tx = (e.clientX / W - .5) * 2; ty = (e.clientY / H - .5) * 2; }, { passive: true });
    window.addEventListener('deviceorientation', function (e) {
      if (e.gamma == null) return;
      tx = Math.max(-1, Math.min(1, e.gamma / 30)); ty = Math.max(-1, Math.min(1, (e.beta - 45) / 30));
    });
    document.addEventListener('visibilitychange', function () { if (document.hidden) running = false; else go(); });
    window.BB3D = { version: 1 };
    go();
  }
  function size() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth; H = window.innerHeight;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cx.setTransform(dpr, 0, 0, dpr, 0, 0);
    s0 = Math.max(W / img.naturalWidth, H / img.naturalHeight) * 1.15;
    if (reduce || !running) draw(0);
  }
  function go() {
    if (reduce) { draw(0); return; }
    if (running) return;
    running = true; requestAnimationFrame(frame);
  }
  function frame(ts) {
    if (!running) return;
    requestAnimationFrame(frame);
    if (ts - last < 33) return;
    last = ts; draw((ts - t0) / 1000);
  }
  function flag(n) { try { return !!window.eval('S.' + n); } catch (e) { return false; } }
  function draw(t) {
    var iw = img.naturalWidth, ih = img.naturalHeight, busy = flag('busy'), ready = flag('ready');
    var gx = tx + .35 * Math.sin(t * .5), gy = ty + .2 * Math.sin(t * .37);
    px += (gx - px) * .08; py += (gy - py) * .08;
    var br = 1 + .012 * Math.sin(t * 1.3) + (busy ? .006 * Math.sin(t * 5) : 0), s = s0 * br;
    var rot = .012 * Math.sin(t * .55) + px * .02, fx = iw * .5, fy = ih * .45, cy = H * .42, i, g;
    cx.globalCompositeOperation = 'source-over'; cx.globalAlpha = 1;
    cx.fillStyle = '#05070c'; cx.fillRect(0, 0, W, H);
    cx.save(); cx.translate(W / 2 - px * 8, cy - py * 6); cx.rotate(rot * .5); cx.scale(s, s); cx.drawImage(img, -fx, -fy); cx.restore();
    cx.save(); cx.translate(W / 2 - px * 22, cy - py * 14); cx.rotate(rot); cx.scale(s * 1.07, s * 1.07);
    cx.drawImage(off, -fx, -fy);
    cx.globalCompositeOperation = 'lighter';
    var blink = (t % 6.5) > 6.3 ? .15 : 1;
    var base = (busy ? .9 + .1 * Math.sin(t * 18) : ready ? .55 + .2 * Math.sin(t * 2.1) : .3 + .1 * Math.sin(t * 3)) * blink;
    for (i = 0; i < EYES.length; i++) {
      var x = EYES[i][0] - fx, y = EYES[i][1] - fy, r = iw * .11 * EYES[i][2] * (busy ? 1.25 : 1);
      g = cx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, 'rgba(160,230,255,' + (.8 * base) + ')');
      g.addColorStop(.35, 'rgba(40,140,255,' + (.35 * base) + ')');
      g.addColorStop(1, 'rgba(0,80,255,0)');
      cx.fillStyle = g; cx.beginPath(); cx.arc(x, y, r, 0, 6.2832); cx.fill();
    }
    cx.restore();
    if (!reduce) {
      if (sp.length < 45 && Math.random() < (busy ? .9 : .35)) sp.push({ x: W * (.15 + Math.random() * .7), y: H * (.45 + Math.random() * .3), vx: (Math.random() - .5) * 18, vy: -20 - Math.random() * 40, l: 0, m: 1.2 + Math.random() * 1.6, z: 1 + Math.random() * 1.6, c: Math.random() > .4 ? '255,170,60' : '255,240,190' });
      cx.globalCompositeOperation = 'lighter';
      for (i = sp.length - 1; i >= 0; i--) {
        var p = sp[i]; p.l += 1 / 30; p.x += p.vx / 30; p.y += p.vy / 30;
        if (p.l > p.m) { sp.splice(i, 1); continue; }
        cx.fillStyle = 'rgba(' + p.c + ',' + (1 - p.l / p.m) * .9 + ')';
        cx.beginPath(); cx.arc(p.x, p.y, p.z, 0, 6.2832); cx.fill();
      }
      cx.globalCompositeOperation = 'source-over';
      var sy = ((t * 70) % (H + 160)) - 80;
      g = cx.createLinearGradient(0, sy - 40, 0, sy + 40);
      g.addColorStop(0, 'rgba(53,230,255,0)'); g.addColorStop(.5, 'rgba(53,230,255,.07)'); g.addColorStop(1, 'rgba(53,230,255,0)');
      cx.fillStyle = g; cx.fillRect(0, sy - 40, W, 80);
    }
    g = cx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, 'rgba(5,7,12,' + (dim * .6) + ')'); g.addColorStop(.55, 'rgba(5,7,12,' + (dim * .9) + ')'); g.addColorStop(1, 'rgba(5,7,12,.88)');
    cx.fillStyle = g; cx.fillRect(0, 0, W, H);
  }
})();

/* ===== Hugging-Face-GGUF-Download. Knopf HF GGUF unten in der Tastenleiste ===== */
(function () {
  var keys = document.getElementById('keys'), sheet = document.getElementById('sheet'), sp = document.getElementById('sp');
  if (!keys || !sheet || !sp || window.BBHF) return;
  var HFH = 'https://huggingface.co/', STORE = 'bl_hfcustom';
  function lst() { try { return JSON.parse(localStorage.getItem(STORE) || '[]'); } catch (e) { return []; } }
  function put(a) { try { localStorage.setItem(STORE, JSON.stringify(a.slice(-30))); } catch (e) {} }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function gb(b) { return b ? (b >= 1073741824 ? (b / 1073741824).toFixed(2) + ' GB' : Math.round(b / 1048576) + ' MB') : 'Größe unbekannt'; }
  var orig = window.models;
  if (typeof orig === 'function') {
    window.models = async function () {
      var o = await orig.apply(this, arguments);
      lst().forEach(function (c) { if (!o.some(function (x) { return x.n === c.n; })) o.push({ n: c.n, mb: c.mb, u: c.u, src: 'HF', note: c.note }); });
      return o.sort(function (a, b) { return a.mb - b.mb; });
    };
  }
  var b = el('button'); b.type = 'button'; b.id = 'khf';
  b.innerHTML = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M7 11l5 5 5-5M5 21h14"/></svg><span>HF GGUF</span>';
  keys.appendChild(b);
  sheet.addEventListener('click', function (e) { if (e.target === sheet) sheet.classList.remove('on'); });
  function parse(q) {
    q = q.trim();
    var m = q.match(/^https?:\/\/(?:www\.)?huggingface\.co\/([^\/\s]+)\/([^\/\s?#]+)(?:\/(?:resolve|blob)\/([^\/]+)\/([^?#]+\.gguf))?/i);
    if (m) return { repo: m[1] + '/' + m[2], rev: m[3] || 'main', file: m[4] ? decodeURIComponent(m[4]) : '' };
    if (/^[\w.-]+\/[\w.-]+$/.test(q)) return { repo: q, rev: 'main', file: '' };
    return null;
  }
  function ui() {
    sp.textContent = '';
    var h = el('h3', null, 'HUGGING FACE GGUF'); sp.appendChild(h);
    var inp = el('input'); inp.type = 'text'; inp.placeholder = 'Suche, user/repo oder .gguf-Link';
    inp.setAttribute('autocapitalize', 'off'); inp.setAttribute('autocorrect', 'off'); inp.spellcheck = false;
    inp.style.cssText = 'width:100%;background:#070a12;color:#fff;border:1px solid #1d2a40;padding:12px;font:16px -apple-system,system-ui,sans-serif;border-radius:0';
    var go = el('button', 'row', 'SUCHEN'); go.type = 'button';
    var msg = el('div', 's', 'Beispiele: qwen coder gguf, bartowski/Llama-3.2-3B-Instruct-GGUF'); msg.style.padding = '0 4px';
    var list = el('div'); list.style.cssText = 'display:flex;flex-direction:column;gap:8px';
    var close = el('button', 'row', 'SCHLIESSEN'); close.type = 'button';
    close.onclick = function () { sheet.classList.remove('on'); };
    [inp, go, msg, list, close].forEach(function (n) { sp.appendChild(n); });
    function run() { var q = inp.value.trim(); if (q) query(q, msg, list); }
    go.onclick = run;
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); run(); } });
    sheet.classList.add('on');
  }
  async function jget(u) { var r = await fetch(u); if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }
  async function query(q, msg, list) {
    list.textContent = ''; msg.textContent = 'Suche ...';
    try {
      if (/^https?:/i.test(q) && !/^https?:\/\/(www\.)?huggingface\.co\//i.test(q)) throw new Error('Nur huggingface.co-Adressen');
      var p = parse(q);
      if (p) return await files(p, msg, list);
      var r = await jget(HFH + 'api/models?search=' + encodeURIComponent(q) + '&filter=gguf&sort=downloads&direction=-1&limit=15');
      if (!r.length) { msg.textContent = 'Keine GGUF-Repos gefunden.'; return; }
      msg.textContent = r.length + ' Repos (nach Downloads). Tippe eines, um die Dateien zu sehen.';
      r.forEach(function (m) {
        var row = el('button', 'row', m.id); row.type = 'button';
        row.appendChild(el('small', null, (m.downloads || 0) + ' Downloads · ' + (m.likes || 0) + ' Likes'));
        row.onclick = function () { files({ repo: m.id, rev: 'main', file: '' }, msg, list); };
        list.appendChild(row);
      });
    } catch (e) { msg.textContent = 'Fehler: ' + (e.message || e); }
  }
  async function files(p, msg, list) {
    list.textContent = ''; msg.textContent = 'Lade Dateiliste ' + p.repo + ' ...';
    try {
      var u = HFH + 'api/models/' + p.repo + (p.rev !== 'main' ? '/revision/' + encodeURIComponent(p.rev) : '') + '?blobs=true';
      var r = await jget(u);
      var fl = (r.siblings || []).filter(function (x) { return /\.gguf$/i.test(x.rfilename) && !/mmproj/i.test(x.rfilename) && (!p.file || x.rfilename === p.file); });
      if (!fl.length) { msg.textContent = 'Keine GGUF-Dateien gefunden (Repo evtl. geschützt).'; return; }
      fl.sort(function (a, c) { return (a.size || 0) - (c.size || 0); });
      msg.textContent = p.repo + ': ' + fl.length + ' Datei(en). Tippe zum Laden.';
      fl.forEach(function (x) {
        var row = el('button', 'row', x.rfilename.split('/').pop()); row.type = 'button';
        row.appendChild(el('small', null, gb(x.size) + (/-\d{5}-of-\d{5}/.test(x.rfilename) ? ' · mehrteilig, nicht unterstützt' : '')));
        row.onclick = function () { pick(p, x); };
        list.appendChild(row);
      });
    } catch (e) { msg.textContent = 'Fehler: ' + (e.message || e); }
  }
  function pick(p, x) {
    var base = x.rfilename.split('/').pop();
    if (/-\d{5}-of-\d{5}/.test(base)) { alert('Mehrteilige GGUF-Dateien werden hier nicht unterstützt.'); return; }
    var mb = x.size ? Math.round(x.size / 1048576) : 0;
    if (mb > 2200 && !confirm('Diese Datei ist ' + gb(x.size) + ' groß. Safari auf dem iPhone beendet den Tab dann womöglich. Trotzdem laden?')) return;
    var n = base.toLowerCase();
    var e = { n: n, mb: mb, u: HFH + p.repo + '/resolve/' + encodeURIComponent(p.rev) + '/' + x.rfilename.split('/').map(encodeURIComponent).join('/'), note: p.repo };
    var a = lst().filter(function (c) { return c.n !== n; }); a.push(e); put(a);
    sheet.classList.remove('on');
    var busy = false;
    try { busy = !!(window.eval('S.ready') || window.eval('S.load')); } catch (er) {}
    if (busy) { try { localStorage.setItem('bl_model', n); } catch (er) {} location.reload(); }
    else if (typeof window.loadModel === 'function') window.loadModel(n);
  }
  b.onclick = ui;
  window.BBHF = { version: 1 };
})();
