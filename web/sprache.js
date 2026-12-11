(function () {
  if (!document.getElementById('kmemo') || typeof runTool !== 'function' || typeof gen !== 'function' || typeof cmd !== 'function') return;
  var stamp = function () { return new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14); };
  var clamp = function (d) { return Math.max(1, Math.min(120, Math.round(+d || 10))); };
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  function toB64(blob) {
    return new Promise(function (ok, no) {
      var fr = new FileReader();
      fr.onload = function () { ok(String(fr.result).split(',')[1]); };
      fr.onerror = no;
      fr.readAsDataURL(blob);
    });
  }
  async function recAudio(sec) {
    var strm;
    try { strm = await navigator.mediaDevices.getUserMedia({ audio: true }); }
    catch (e) { pr('e', 'Mikrofon verweigert (Safari: Einstellungen für Webseiten).'); return 'FEHLER: Mikrofon verweigert'; }
    var mt = ['audio/mp4', 'audio/webm;codecs=opus', 'audio/webm'].find(function (t) { return window.MediaRecorder && MediaRecorder.isTypeSupported(t); });
    var mr;
    try { mr = new MediaRecorder(strm, mt ? { mimeType: mt } : undefined); }
    catch (e) { strm.getTracks().forEach(function (t) { t.stop(); }); pr('e', 'Aufnahme nicht möglich: ' + e.message); return 'FEHLER: ' + e.message; }
    var ch = [];
    mr.ondataavailable = function (e) { if (e.data && e.data.size) ch.push(e.data); };
    var stopped = new Promise(function (ok) { mr.onstop = ok; });
    var t0 = Date.now(), ln = pr('e', '● REC 0 / ' + sec + ' s'), btn = document.getElementById('kmemo');
    btn.classList.add('on');
    var iv = setInterval(function () { ln.textContent = '● REC ' + Math.floor((Date.now() - t0) / 1000) + ' / ' + sec + ' s'; }, 250);
    mr.start(250);
    await wait(sec * 1000);
    mr.stop();
    await stopped;
    clearInterval(iv);
    strm.getTracks().forEach(function (t) { t.stop(); });
    btn.classList.remove('on');
    var type = mr.mimeType || 'audio/mp4', blob = new Blob(ch, { type: type });
    var ext = /mp4/.test(type) ? 'm4a' : 'webm', path = 'inbox/audio/memo-' + stamp() + '.' + ext;
    ln.className = 'l s';
    ln.textContent = 'Memo ' + sec + ' s · ' + Math.round(blob.size / 1024) + ' KB';
    var au = document.createElement('audio');
    au.controls = true;
    au.src = URL.createObjectURL(blob);
    document.getElementById('out').appendChild(au);
    try {
      var r = await P('/api/blob', { path: path, b64: await toB64(blob) });
      if (r.error) throw new Error(r.error);
      pr('o', '✓ gespeichert: ' + path);
      return 'ok, Audio ' + sec + ' s gespeichert: ' + path + '. Eine Transkription ist damit nicht passiert.';
    } catch (e) {
      pr('e', '✕ nicht gespeichert (Server aus). Memo bleibt nur hier hörbar.');
      return 'Aufnahme ok, aber nicht gespeichert: ' + e.message;
    }
  }
  function recText(sec) {
    return new Promise(function (ok) {
      if (!SR) { pr('e', 'Spracherkennung nicht verfügbar. Nutze das Mikrofon der iOS-Tastatur.'); ok('FEHLER: Spracherkennung nicht verfuegbar'); return; }
      var r = new SR();
      r.lang = 'de-DE'; r.continuous = true; r.interimResults = true;
      var fin = '', tmp = '', t0 = Date.now(), ln = pr('e', '● HÖRE ZU 0 / ' + sec + ' s');
      var iv = setInterval(function () { ln.textContent = '● HÖRE ZU ' + Math.floor((Date.now() - t0) / 1000) + ' / ' + sec + ' s'; }, 250);
      var tm = setTimeout(function () { try { r.stop(); } catch (e) {} }, sec * 1000);
      r.onresult = function (e) {
        fin = ''; tmp = '';
        for (var i = 0; i < e.results.length; i++) {
          var x = e.results[i];
          if (x.isFinal) fin += x[0].transcript + ' '; else tmp += x[0].transcript;
        }
      };
      r.onerror = function (e) { LOG('Memo-Text: ' + e.error); };
      r.onend = async function () {
        clearInterval(iv); clearTimeout(tm);
        var text = (fin + tmp).trim();
        ln.className = 'l s'; ln.textContent = 'Zuhören beendet';
        if (!text) { ok('Nichts erkannt'); return; }
        var path = 'inbox/memo-' + stamp() + '.md';
        pr('o', 'Transkript: ' + text);
        try { await fs.write(path, '# Sprachmemo ' + new Date().toLocaleString('de-DE') + '\n\n' + text + '\n'); } catch (e) {}
        ok('Transkript gespeichert in ' + path + ': ' + text);
      };
      try { r.start(); } catch (e) { clearInterval(iv); clearTimeout(tm); ok('FEHLER: ' + e.message); }
    });
  }
  var oldRun = runTool;
  runTool = async function (name, a) {
    if (name !== 'record_speech') return oldRun(name, a);
    a = a || {};
    var sec = clamp(a.duration), tr = a.transcribe === true || a.transcribe === 'true';
    if (!confirm('Bumblebee will ' + sec + ' Sekunden ' + (tr ? 'zuhören und mitschreiben' : 'aufnehmen') + '. Erlauben?')) return 'Nutzer hat abgelehnt';
    return tr ? recText(sec) : recAudio(sec);
  };
  var EXTRA = '\nWeiteres Werkzeug: ' + JSON.stringify({ name: 'record_speech', description: 'Nimmt Sprache vom Mikrofon auf und speichert sie als Sprachmemo. duration = Sekunden (1 bis 120). Mit transcribe=true wird mitgeschrieben statt Audio gespeichert.', parameters: { type: 'object', properties: { duration: { type: 'number' }, transcribe: { type: 'boolean' } }, required: ['duration'] } });
  var oldGen = gen;
  gen = async function (msgs, on) {
    if (msgs[0] && msgs[0].role === 'system' && msgs[0].content.indexOf('record_speech') < 0) msgs[0].content += EXTRA;
    return oldGen(msgs, on);
  };
  var oldCmd = cmd;
  cmd = async function (line) {
    var m = line.trim().match(/^\/(?:memo|aufnahme)\s+(\d+)(\s+text)?$/i);
    if (m) { var res = await (m[2] ? recText : recAudio)(clamp(m[1])); return pr('s', res); }
    return oldCmd(line);
  };
  setTimeout(function () { pr('s', 'Memo mit Dauer: /memo 15 speichert 15 s Audio, /memo 15 text schreibt mit. Das Modell kann record_speech aufrufen.'); }, 1500);
})();
