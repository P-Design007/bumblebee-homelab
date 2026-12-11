(function () {
  if (!document.getElementById('chips') || !document.getElementById('out') || window.BBFX) return;
  var FPS = 30, DT = 1000 / FPS;
  var Y = '#ffc400', YD = '#c79a00', K = '#0b0d12', M = '#2a303c', C = '#35e6ff', MONO = 'ui-monospace,"SF Mono",Menlo,monospace';
  var PARTS = [
    { p: [[-35,-14],[-27,-16],[27,-16],[35,-8],[35,14],[-35,14]], f: Y, s: 1, c: [-68,-24,0,1,1], r: [-17,-52,90,1.3,.7], d: 0 },
    { p: [[-35,-14],[35,-14],[35,14],[-35,14]], f: Y, s: 1, c: [0,-22,0,1,1], r: [17,-52,90,1.3,.7], d: .06 },
    { p: [[-35,-12],[25,-14],[35,-6],[35,12],[-35,12]], f: Y, s: 1, c: [68,-22,0,1,1], r: [-56,-140,100,1,.8], d: .12 },
    { p: [[-22,-10],[22,-10],[22,10],[-22,10]], f: YD, s: 0, c: [-4,-32,0,1,1], r: [56,-140,80,1.7,1], d: .18 },
    { p: [[-34,12],[-22,-16],[22,-16],[36,12]], f: Y, s: 1, c: [-6,-46,0,1,1], r: [0,-138,180,1.15,2.6], d: .22 },
    { p: [[-20,8],[-12,-12],[14,-12],[24,8]], f: '#1b6f86', s: 0, c: [-4,-46,0,1,1], r: [0,-138,180,.55,1.1], d: .26, glow: 1 },
    { p: [[-14,-12],[14,-12],[16,2],[10,12],[-10,12],[-16,2]], f: Y, s: 0, c: [-4,-50,0,.01,.01], r: [0,-200,0,1,1], d: .5, head: 1 }
  ];
  var WHEELS = [{ c: [62,-17], r: [34,-40], d: .1 }, { c: [-62,-17], r: [-34,-40], d: .04 }];
  var cv, cx, W, H, k, gx, gy, running = false, t0 = 0, drawn = -1, speed = 1, mode = 'intro', label = '', sub = '', seed = 1, total = 3.7, hold = 0;
  var stats = { frames: 0, start: 0, last: 0 };
  function cl(t) { return t < 0 ? 0 : t > 1 ? 1 : t; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function ease(t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function easeOut(t) { return 1 - Math.pow(1 - t, 3); }
  function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
  function setup() {
    if (cv) return;
    cv = document.createElement('canvas');
    cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100dvh;pointer-events:none;z-index:15';
    cv.setAttribute('aria-hidden', 'true');
    document.body.appendChild(cv);
    cx = cv.getContext('2d');
  }
  function size() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth; H = window.innerHeight;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cx.setTransform(dpr, 0, 0, dpr, 0, 0);
    k = Math.min(W / 300, H / 560); gx = W / 2; gy = H * 0.6;
  }
  function modelName() {
    var c = document.querySelector('#chips .chip.ok');
    return c ? c.textContent.trim().toUpperCase() : '';
  }
  function poly(pts) {
    cx.beginPath(); cx.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length; i++) cx.lineTo(pts[i][0], pts[i][1]);
    cx.closePath();
  }
  function spaced(txt, x, y, sp) {
    var w = 0, i; for (i = 0; i < txt.length; i++) w += cx.measureText(txt[i]).width + sp;
    var px = x - w / 2; cx.textAlign = 'left';
    for (i = 0; i < txt.length; i++) { cx.fillText(txt[i], px, y); px += cx.measureText(txt[i]).width + sp; }
  }
  function wheel(x, y, rot, a) {
    cx.save(); cx.translate(x, y); cx.globalAlpha *= a;
    cx.fillStyle = K; cx.beginPath(); cx.arc(0, 0, 16, 0, 6.2832); cx.fill();
    cx.fillStyle = '#9aa7bb'; cx.beginPath(); cx.arc(0, 0, 10, 0, 6.2832); cx.fill();
    cx.rotate(rot); cx.strokeStyle = K; cx.lineWidth = 2.2;
    for (var i = 0; i < 5; i++) { cx.rotate(1.2566); cx.beginPath(); cx.moveTo(0, 0); cx.lineTo(10, 0); cx.stroke(); }
    cx.fillStyle = Y; cx.beginPath(); cx.arc(0, 0, 3, 0, 6.2832); cx.fill();
    cx.restore();
  }
  function part(P, tt, bodyX, pitch) {
    var u = cl((tt - P.d) / .7), e = ease(u), i, v = [];
    for (i = 0; i < 5; i++) v.push(lerp(P.c[i], P.r[i], e));
    var lift = Math.sin(Math.PI * u) * 26 * (P.d < .2 ? -.7 : 1);
    cx.save();
    cx.translate(v[0] + (u < 1 ? bodyX : bodyX * (1 - e)), v[1] - lift);
    cx.rotate(v[2] * Math.PI / 180); cx.scale(v[3], v[4]);
    poly(P.p); cx.fillStyle = P.f;
    if (P.glow && u > .6) { cx.shadowColor = C; cx.shadowBlur = 12; cx.fillStyle = '#2fd8f5'; }
    cx.fill(); cx.shadowBlur = 0;
    cx.lineWidth = 1.4 / Math.max(.4, Math.min(v[3], v[4])); cx.strokeStyle = K; cx.stroke();
    if (P.s) { cx.fillStyle = K; cx.fillRect(-30, -5, 60, 3); cx.fillRect(-30, 2, 60, 3); }
    cx.restore();
    return { u: u, x: v[0], y: v[1] };
  }
  function sparks(t, x, y, n, power) {
    for (var i = 0; i < n; i++) {
      var a = rnd() * 6.28, s = (20 + rnd() * 60) * power, life = (t * 3 + rnd()) % 1;
      cx.fillStyle = rnd() > .5 ? '#ffb347' : '#fff3c4';
      cx.globalAlpha = 1 - life;
      cx.fillRect(x + Math.cos(a) * s * life, y + Math.sin(a) * s * life - 6 * life, 2.2, 2.2);
    }
    cx.globalAlpha = 1;
  }
  function render(t) {
    var T_DRIVE = .85, T_BRAKE = 1.05, T_TR = 1.05, T_FLASH = 2.25, T_HOLD = 2.5, T_FADE = total - .4;
    cx.clearRect(0, 0, W, H);
    var over = 1 - cl((t - T_FADE) / .4), inA = cl(t / .25);
    var A = over * inA;
    seed = 7 + Math.floor(t * FPS);
    cx.globalAlpha = A;
    var g = cx.createRadialGradient(W / 2, H * .55, 20, W / 2, H * .55, Math.max(W, H) * .8);
    g.addColorStop(0, 'rgba(5,7,12,.45)'); g.addColorStop(1, 'rgba(5,7,12,.82)');
    cx.fillStyle = g; cx.fillRect(0, 0, W, H);
    cx.fillStyle = 'rgba(53,230,255,.55)'; cx.fillRect(0, gy, W, 1.5);
    var gl = cx.createLinearGradient(0, gy, 0, gy + 40); gl.addColorStop(0, 'rgba(53,230,255,.14)'); gl.addColorStop(1, 'rgba(53,230,255,0)');
    cx.fillStyle = gl; cx.fillRect(0, gy, W, 40);
    cx.save(); cx.translate(gx, gy); cx.scale(k, k);
    var drive = easeOut(cl(t / T_DRIVE));
    var bodyX = lerp(-W / k * .75, 0, drive);
    var tt = Math.max(0, t - T_TR), tp = cl(tt / 1.2);
    var pitch = t > T_DRIVE && t < T_TR + .1 ? Math.sin(cl((t - T_DRIVE) / .25) * Math.PI) * -.05 : 0;
    cx.fillStyle = 'rgba(0,0,0,.45)'; cx.beginPath(); cx.ellipse(bodyX * (1 - tp), 4, lerp(110, 60, tp), 8, 0, 0, 6.2832); cx.fill();
    if (t < T_DRIVE) {
      cx.strokeStyle = 'rgba(233,238,247,.35)'; cx.lineWidth = 1.5;
      for (var s = 0; s < 7; s++) {
        var ly = -10 - s * 9 - rnd() * 4, lx = bodyX - 110 - rnd() * 90;
        cx.beginPath(); cx.moveTo(lx, ly); cx.lineTo(lx - 50 - 60 * (1 - drive), ly); cx.stroke();
      }
    }
    cx.save(); cx.translate(bodyX * (1 - tp), 0); cx.rotate(pitch); cx.translate(-bodyX * (1 - tp), 0);
    for (var wi = 0; wi < WHEELS.length; wi++) {
      var Wd = WHEELS[wi], u = cl((tt - Wd.d) / .7), e = ease(u);
      wheel(lerp(Wd.c[0], Wd.r[0], e) + (u < 1 ? bodyX : bodyX * (1 - e)), lerp(Wd.c[1], Wd.r[1], e) - Math.sin(Math.PI * u) * 18, bodyX / 16 * 2 + t * 2, 1);
    }
    var info = [];
    for (var pi = 0; pi < PARTS.length; pi++) {
      var P = PARTS[pi];
      if (P.head) {
        var hu = cl((tt - P.d) / .55);
        if (hu <= 0) continue;
        cx.save(); cx.translate(0, -188 + (1 - ease(hu)) * 14); cx.fillStyle = M; cx.fillRect(-7, 0, 14, 16); cx.restore();
      }
      info.push(part(P, tt, bodyX, pitch));
    }
    if (t < T_TR + .35) {
      cx.fillStyle = '#fff6d6'; cx.fillRect(bodyX + 98, -30, 5, 4);
      cx.fillStyle = '#ff4040'; cx.fillRect(bodyX - 104, -30, 4, 4);
    }
    var ra = cl((tt - .7) / .5);
    if (ra > 0) {
      cx.globalAlpha = A * ra; cx.fillStyle = M;
      cx.beginPath(); cx.arc(-56, -102, 8, 0, 6.2832); cx.arc(56, -100, 8, 0, 6.2832); cx.fill();
      cx.fillStyle = K; cx.fillRect(-27, -9, 20, 9); cx.fillRect(7, -9, 20, 9);
      cx.globalAlpha = A;
    }
    var headU = cl((tt - .5) / .55);
    if (headU > 0) {
      var ey = -200 + (1 - ease(headU)) * 14;
      cx.fillStyle = K; cx.fillRect(-11, ey - 3, 22, 8);
      var ig = cl((t - T_FLASH) / .15), flick = t > T_HOLD ? .85 + .15 * Math.sin(t * 14) : 1;
      cx.shadowColor = C; cx.shadowBlur = 14 * ig; cx.fillStyle = ig > 0 ? C : '#143b47'; cx.globalAlpha = A * (.25 + .75 * ig) * flick;
      cx.fillRect(-9, ey - 2, 7, 5); cx.fillRect(2, ey - 2, 7, 5);
      cx.shadowBlur = 0; cx.globalAlpha = A;
      cx.fillStyle = Y; poly([[-16, ey - 8], [-22, ey - 22], [-11, ey - 12]]); cx.fill(); poly([[16, ey - 8], [22, ey - 22], [11, ey - 12]]); cx.fill();
    }
    cx.restore();
    if (t > T_DRIVE - .1 && t < T_TR + .15) sparks(t, bodyX - 58, -2, 14, 1.2);
    if (t > T_TR && t < T_FLASH) {
      for (var ii = 0; ii < info.length; ii++) { var q = info[ii]; if (q.u > .85 && q.u < 1) sparks(t + ii, q.x, q.y, 6, .9); }
    }
    if (t > T_FLASH && t < T_FLASH + .5) {
      var fu = cl((t - T_FLASH) / .5);
      cx.strokeStyle = 'rgba(53,230,255,' + (1 - fu) + ')'; cx.lineWidth = 3 * (1 - fu) + 1;
      cx.beginPath(); cx.arc(0, -138, lerp(20, 190, easeOut(fu)), 0, 6.2832); cx.stroke();
      cx.fillStyle = 'rgba(255,255,255,' + .22 * (1 - fu) + ')'; cx.beginPath(); cx.arc(0, -138, 130, 0, 6.2832); cx.fill();
    }
    cx.restore();
    if (t > T_HOLD - .1) {
      var n1 = Math.min(label.length, Math.floor((t - T_HOLD) * 36)), n2 = Math.min(sub.length, Math.floor((t - T_HOLD - .35) * 36));
      cx.globalAlpha = A;
      cx.font = '800 ' + Math.round(15 * Math.min(1.3, W / 340)) + 'px ' + MONO;
      cx.fillStyle = Y; spaced(label.slice(0, Math.max(0, n1)), W / 2, gy + 44 * k / 1.3, 3);
      if (sub) { cx.font = '700 ' + Math.round(12 * Math.min(1.3, W / 340)) + 'px ' + MONO; cx.fillStyle = C; spaced(sub.slice(0, Math.max(0, n2)), W / 2, gy + 66 * k / 1.3, 2); }
    }
    cx.globalAlpha = 1;
  }
  function labels() {
    if (mode === 'model') { label = 'MODELL VERBUNDEN'; sub = modelName(); } else { label = 'BUMBLEBEE ONLINE'; sub = ''; }
  }
  function loop(ts) {
    if (!running) return;
    requestAnimationFrame(loop);
    var n = Math.floor((ts - t0 + 2) / DT);
    if (n <= drawn) return;
    drawn = n; labels();
    var t = n / FPS * speed;
    stats.frames++; stats.last = ts;
    if (t >= total) { stop(); return; }
    render(t);
  }
  function stop() {
    running = false;
    if (cx) cx.clearRect(0, 0, cv.width, cv.height);
    if (cv) cv.style.display = 'none';
  }
  function allowed() {
    try { if (localStorage.getItem('bl_fx') === '0') return false; } catch (e) {}
    if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return false;
    return !document.hidden;
  }
  function play(m) {
    if (!allowed()) return;
    if (running) { if (m === 'model') mode = 'model'; return; }
    setup(); cv.style.display = 'block'; size();
    mode = m; speed = m === 'model' ? 1.2 : 1; total = 3.7;
    drawn = -1; running = true; stats = { frames: 0, start: performance.now(), last: 0 };
    t0 = performance.now(); requestAnimationFrame(loop);
  }
  function debugAt(t, m) { setup(); cv.style.display = 'block'; size(); mode = m || 'intro'; speed = 1; total = 3.7; labels(); render(t); }
  new MutationObserver(function (ms) {
    ms.forEach(function (m) {
      m.addedNodes.forEach(function (n) { if (n.nodeType === 1 && /^\[3\/3\] bereit/.test(n.textContent || '')) play('model'); });
    });
  }).observe(document.getElementById('out'), { childList: true });
  window.addEventListener('resize', function () { if (running) size(); });
  window.BBFX = { play: play, stop: stop, debugAt: debugAt, stats: function () { return stats; }, enable: function (on) { try { localStorage.setItem('bl_fx', on ? '1' : '0'); } catch (e) {} } };
  setTimeout(function () {
    var last = 0; try { last = +sessionStorage.getItem('bbfx_t') || 0; sessionStorage.setItem('bbfx_t', String(Date.now())); } catch (e) {}
    if (Date.now() - last > 15000) play('intro');
  }, 60);
})();
