interface BBState {
  server: boolean;
  persisted: boolean | null;
  usedMB: number;
  quotaMB: number;
  wake: boolean;
  fails: number;
}
const st: BBState = { server: false, persisted: null, usedMB: 0, quotaMB: 0, wake: false, fails: 0 };
const el: HTMLElement = document.createElement('div');
el.style.cssText = 'position:fixed;left:6px;bottom:6px;z-index:99999;font:11px/1.3 monospace;color:#fff;background:rgba(0,0,0,.7);padding:3px 7px;border-radius:6px;pointer-events:none;max-width:92vw';
document.body.appendChild(el);
function mb(n: number): number { return Math.round(n / 1048576); }
async function ping(): Promise<boolean> {
  try {
    const r: Response = await fetch('/api/ping?t=' + Date.now(), { cache: 'no-store' });
    return r.ok;
  } catch (e) { return false; }
}
async function askPersist(): Promise<void> {
  try { if (navigator.storage && navigator.storage.persist) st.persisted = await navigator.storage.persist(); } catch (e) {}
}
async function refreshStorage(): Promise<void> {
  try {
    if (navigator.storage && navigator.storage.estimate) {
      const e = await navigator.storage.estimate();
      st.usedMB = mb(e.usage || 0);
      st.quotaMB = mb(e.quota || 0);
    }
    if (navigator.storage && navigator.storage.persisted) st.persisted = await navigator.storage.persisted();
  } catch (e) {}
}
let lock: any = null;
async function wake(): Promise<void> {
  try {
    const nav: any = navigator;
    if (nav.wakeLock && document.visibilityState === 'visible' && !lock) {
      lock = await nav.wakeLock.request('screen');
      st.wake = true;
      lock.addEventListener('release', () => { lock = null; st.wake = false; });
    }
  } catch (e) { st.wake = false; }
}
function draw(): void {
  const srv: string = st.server ? 'Server \u25cf' : 'Server \u25cb AUS: a-Shell nach vorn';
  const per: string = st.persisted === null ? '?' : (st.persisted ? 'ja' : 'nein');
  el.textContent = 'BB ' + srv + ' | Speicher ' + st.usedMB + '/' + st.quotaMB + ' MB | dauerhaft ' + per + ' | wach ' + (st.wake ? 'ja' : 'nein');
  el.style.background = st.server ? 'rgba(0,0,0,.7)' : 'rgba(160,30,30,.9)';
}
async function tick(): Promise<void> {
  st.server = await ping();
  st.fails = st.server ? 0 : st.fails + 1;
  await refreshStorage();
  draw();
}
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') { wake(); tick(); } });
window.addEventListener('pageshow', () => { tick(); });
document.addEventListener('click', () => { wake(); askPersist(); }, { once: true });
setInterval(tick, 4000);
askPersist().then(tick);
(window as any).BB = { st, ping, tick };
