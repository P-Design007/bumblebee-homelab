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
  window.BBTHEME = { version: 1, icons: I, face: face };
})();
