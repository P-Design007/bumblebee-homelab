import os,sys,time,threading,urllib.parse,traceback,zlib,struct,json,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)) or os.getcwd()
LOG=os.path.join(HERE,"bb_log.txt")
def log(m):
    s=time.strftime("%H:%M:%S ")+str(m)
    print(s);sys.stdout.flush()
    try:
        with open(LOG,"a",encoding="utf-8") as f:
            f.write(s+"\n");f.flush();os.fsync(f.fileno())
    except Exception:pass
os.chdir(HERE);sys.path.insert(0,HERE)
WLLAMA_URL=os.environ.get("BB_WLLAMA_URL","https://registry.npmjs.org/@wllama/wllama/-/wllama-4.0.0.tgz")
COMPAT_URL=os.environ.get("BB_COMPAT_URL","https://registry.npmjs.org/@wllama/wllama-compat/-/wllama-compat-4.0.0.tgz")
RAW=os.environ.get("BB_RAW","https://raw.githubusercontent.com/P-Design007/bumblebee-homelab/ui-3d/")
FILES=["bumblebee_lab.py","web/lokal.html","web/theme.js","web/transform.js","web/bbimport.js","web/memguard.js","web/sw.js","README.md","bb.py"]
BUILD_FILES=["web/lokal.html","web/theme.js","web/transform.js","web/bbimport.js","web/memguard.js","web/sw.js"]
BUILD_JS='<script>(function(){fetch("/api/build",{cache:"no-store"}).then(function(r){return r.json()}).then(function(j){var k="bl_build",o=localStorage.getItem(k);localStorage.setItem(k,j.build);if(o&&o!==j.build){var p=[];if(navigator.serviceWorker)p.push(navigator.serviceWorker.getRegistrations().then(function(rs){return Promise.all(rs.map(function(r){return r.unregister()}))}));p.push(caches.keys().then(function(ks){return Promise.all(ks.map(function(x){return caches.delete(x)}))}));Promise.all(p).then(function(){location.reload()})}}).catch(function(){})})()</script>'
RESET_HTML='<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><body style="background:#05070c;color:#ffc400;font:16px ui-monospace,Menlo,monospace;padding:24px">Cache wird gel\u00f6scht ...<script>(async()=>{try{for(const r of await navigator.serviceWorker.getRegistrations())await r.unregister()}catch(e){}try{for(const k of await caches.keys())await caches.delete(k)}catch(e){}try{localStorage.removeItem("bl_build")}catch(e){}document.body.append(" fertig");setTimeout(()=>location.replace("/?v="+Date.now()),700)})()</script></body>'
URL_TAG='<script src="/web/bbimport.js"></script>\n<script src="/web/memguard.js"></script>\n'
ICON_TAG='<link rel="apple-touch-icon" href="/web/icon-180.png">'
HEAD_TAG='<link rel="manifest" href="/manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Bumblebee">'+ICON_TAG
HF="https://huggingface.co/"
CAT_JS=("[{n:'granite-4.0-1b-q4_k_m.gguf',mb:1045,u:'"+HF+"ibm-granite/granite-4.0-1b-GGUF/resolve/main/granite-4.0-1b-Q4_K_M.gguf',note:'Code und Deutsch'},"
        "{n:'qwen2.5-coder-1.5b-q4_k_m.gguf',mb:986,u:'"+HF+"bartowski/Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/main/Qwen2.5-Coder-1.5B-Instruct-Q4_K_M.gguf',note:'Code'},"
        "{n:'llama-3.2-3b-q4_k_m.gguf',mb:1926,u:'"+HF+"bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q4_K_M.gguf',note:'3B, Deutsch, kann Safari beenden'}]")
def make_png(size):
    R=size*0.46;s3=3**0.5
    def hexa(ax,ay,r):return ax<=r*s3/2 and ay+ax/s3<=r
    rows=[]
    for y in range(size):
        row=bytearray([0])
        for x in range(size):
            ax=abs(x+0.5-size/2);ay=abs(y+0.5-size/2)
            if hexa(ax,ay,R*0.30):c=(255,176,0)
            elif hexa(ax,ay,R*0.62):c=(0,0,0)
            elif hexa(ax,ay,R):c=(255,176,0)
            else:c=(0,0,0)
            row+=bytes(c)
        rows.append(bytes(row))
    def chunk(t,d):
        b=t+d;return struct.pack(">I",len(d))+b+struct.pack(">I",zlib.crc32(b)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(rows),9))+chunk(b"IEND",b"")
def ensure_icons():
    out=[]
    for n,sz in (("icon-180.png",180),("icon-512.png",512)):
        p=os.path.join(HERE,"web",n)
        if not os.path.exists(p) or os.path.getsize(p)<100:
            with open(p,"wb") as f:f.write(make_png(sz))
            out.append(n+" neu")
        else:out.append(n+" da")
    return out
def update_files():
    import urllib.request
    res=[]
    for rel in FILES:
        try:
            req=urllib.request.Request(RAW+rel+"?nocache=%d"%int(time.time()),headers={"Cache-Control":"no-cache","User-Agent":"bumblebee-updater"})
            data=urllib.request.urlopen(req,timeout=40).read()
            if len(data)<50 or data.lstrip().startswith(b"404"):raise ValueError("leer oder 404")
            p=os.path.join(HERE,rel);os.makedirs(os.path.dirname(p),exist_ok=True)
            old=None
            if os.path.exists(p):
                with open(p,"rb") as f:old=f.read()
            if old!=data:
                with open(p+".tmp","wb") as f:f.write(data)
                os.replace(p+".tmp",p);res.append("NEU    "+rel+" ("+str(len(data))+" B)")
            else:res.append("gleich "+rel)
        except Exception as e:res.append("FEHLER "+rel+": "+repr(e))
    return res
def build_id():
    h=hashlib.md5()
    for rel in BUILD_FILES:
        try:
            with open(os.path.join(HERE,rel),"rb") as f:h.update(f.read())
        except OSError:pass
    return h.hexdigest()[:10]
def make_silence(path,seconds=1800,rate=8000):
    import wave
    w=wave.open(path,"wb");w.setnchannels(1);w.setsampwidth(1);w.setframerate(rate)
    chunk=bytes([128])*rate
    for _ in range(seconds):w.writeframes(chunk)
    w.close()
def keepalive():
    p=os.path.join(HERE,"silence.wav")
    try:
        if not os.path.exists(p):make_silence(p)
    except Exception as e:
        log("keep: silence.wav nicht erzeugt: "+repr(e));return
    log("keep: play silence.wav (30 Min) startet")
    rc=os.system('play "%s"'%p)
    log("keep: play meldet Code %s. Ein Player-Fenster ist dabei normal."%rc)
def esm_bad():
    d=os.path.join(HERE,"web","esm");bad=[]
    for root,_,files in os.walk(d):
        for n in files:
            f=os.path.join(root,n)
            with open(f,"rb") as fh:h=fh.read(64)
            if n.endswith(".wasm"):ok=h[:4]==b"\0asm"
            elif n.endswith((".js",".mjs")):ok=os.path.getsize(f)>2000 and not h.lstrip().startswith(b"<") and not h.startswith(b"404")
            else:ok=True
            if not ok:bad.append(f)
    return bad
def pull(url,prefix,dest,exts):
    import urllib.request,tarfile
    tmp=os.path.join(HERE,"pkg.tgz.tmp")
    r=urllib.request.urlopen(url,timeout=60)
    total=int(r.headers.get("Content-Length") or 0);got=0;last=time.time()
    with open(tmp,"wb") as f:
        while True:
            c=r.read(262144)
            if not c:break
            f.write(c);got+=len(c)
            if time.time()-last>5:
                log("2b Download %d von %d MB"%(got>>20,total>>20));last=time.time()
    n=0
    with tarfile.open(tmp,"r:gz") as t:
        for m in t.getmembers():
            if m.isfile() and m.name.startswith(prefix) and m.name.endswith(exts):
                out=os.path.join(dest,m.name[len(prefix):]);os.makedirs(os.path.dirname(out),exist_ok=True)
                with open(out,"wb") as f:f.write(t.extractfile(m).read())
                n+=1
    os.remove(tmp)
    return n
def heal_wllama():
    d=os.path.join(HERE,"web","esm");os.makedirs(d,exist_ok=True)
    for f in esm_bad():os.remove(f)
    cdir=os.path.join(d,"compat","wasm")
    main_ok=os.path.exists(os.path.join(d,"index.js")) and any(n.endswith(".wasm") for r,_,fs in os.walk(d) if "compat" not in r for n in fs)
    compat_ok=os.path.exists(os.path.join(cdir,"wllama.wasm"))
    msgs=[]
    if not main_ok:
        log("2b wllama fehlt oder ist defekt, lade "+WLLAMA_URL)
        msgs.append("wllama geladen: %d Dateien"%pull(WLLAMA_URL,"package/esm/",d,(".js",".mjs",".wasm")))
    if not compat_ok:
        log("2b Safari-Variante (compat) fehlt, lade "+COMPAT_URL)
        try:msgs.append("compat geladen: %d Dateien"%pull(COMPAT_URL,"package/wasm/",cdir,(".wasm",)))
        except Exception as e:msgs.append("compat nicht geladen ("+repr(e)+"), Safari holt sie dann aus dem Netz")
    return "; ".join(msgs) or "wllama ok"
def check_esm():
    d=os.path.join(HERE,"web","esm");out=[]
    for root,_,files in os.walk(d):
        for n in sorted(files):
            f=os.path.join(root,n)
            out.append("%s %d B"%(os.path.relpath(f,d),os.path.getsize(f)))
    return out
def heal_bg():
    try:log("2 "+heal_wllama())
    except Exception as e:log("2 wllama konnte nicht geladen werden: "+repr(e)+" (Internet an?)")
    log("2c Dateien in web/esm: "+"; ".join(check_esm()))
def selftest(port):
    import urllib.request
    err=""
    for i in range(10):
        try:
            r=urllib.request.urlopen("http://127.0.0.1:%d/api/ping"%port,timeout=3)
            return "ok "+r.read(60).decode()
        except Exception as e:
            err=repr(e);time.sleep(0.5)
    return "FEHLER "+err
def patch_manifest(txt):
    try:m=json.loads(txt)
    except Exception:m={}
    m.update({"name":"Bumblebee","short_name":"Bumblebee","start_url":"/","scope":"/","display":"standalone","background_color":"#000000","theme_color":"#000000"})
    m["icons"]=[{"src":"/web/icon-180.png","sizes":"180x180","type":"image/png"},{"src":"/web/icon-512.png","sizes":"512x512","type":"image/png","purpose":"any"}]
    return json.dumps(m)
def patch_lab(h):
    import re
    done=[]
    def sub(name,a,b,count=1):
        nonlocal h
        if a in h:h=h.replace(a,b,count);done.append(name)
    sub("skripte",'<script>',URL_TAG+'<script>')
    sub("import-leiter","mod=await import(u);","mod=await window.BBIMPORT(u);if(window.BBREADY)await window.BBREADY;")
    sub("modelle-500-bis-4000MB","m.mb<=1000","m.mb<=4000&&m.mb>=500")
    h2=re.sub(r"const CAT=\[.*?\];",lambda m:"const CAT="+CAT_JS+";",h,count=1,flags=re.S)
    if h2!=h:h=h2;done.append("katalog")
    sub("app-icon","</head>",HEAD_TAG+"</head>")
    return h,done
def patch_lokal(h):
    done=[]
    if "apple-touch-icon" not in h and "</head>" in h:h=h.replace("</head>",ICON_TAG+"</head>",1);done.append("app-icon")
    if "/api/build" not in h and "</head>" in h:h=h.replace("</head>",BUILD_JS+"</head>",1);done.append("build-check")
    return h,done
def patch_mem(h):
    import re
    done=[]
    a="import(CDN + 'index.js')"
    if a in h:h=h.replace(a,"(window.BBIMPORT?window.BBIMPORT('/web/esm/index.js'):import('/web/esm/index.js')).catch(() => import(CDN + 'index.js'))",1);done.append("gemeinsames-wllama")
    h2=re.sub(r"\(async \(\) => \{(\s*)let mod;",lambda m:"window.BBREADY = (async () => {"+m.group(1)+"let mod;",h,count=1)
    if h2!=h:h=h2;done.append("BBREADY")
    return h,done
def read(rel):
    with open(os.path.join(HERE,rel),encoding="utf-8") as f:return f.read()
def install(L):
    old=L.H.static
    def static(self,p):
        q=urllib.parse.unquote(p)
        if q=="/api/build" or q=="/reset":
            b=(json.dumps({"build":build_id()}) if q=="/api/build" else RESET_HTML).encode("utf-8")
            self.heads(200,"application/json" if q=="/api/build" else "text/html; charset=utf-8",len(b))
            if self.command!="HEAD":self.wfile.write(b)
            return
        has_lokal=os.path.exists(os.path.join(HERE,"web","lokal.html"))
        if q=="/":q="/web/lokal.html" if has_lokal else "/web/lab.html"
        fn={"/web/lab.html":lambda t:patch_lab(t)[0],"/web/lokal.html":lambda t:patch_lokal(t)[0],"/web/memguard.js":lambda t:patch_mem(t)[0],"/manifest.webmanifest":patch_manifest}.get(q)
        if fn:
            try:
                try:t=read(q[1:])
                except OSError:
                    if q!="/manifest.webmanifest":raise
                    t="{}"
                b=fn(t).encode("utf-8")
                ct={"/web/lab.html":"text/html; charset=utf-8","/web/lokal.html":"text/html; charset=utf-8","/web/memguard.js":"text/javascript","/manifest.webmanifest":"application/manifest+json"}[q]
                self.heads(200,ct,len(b))
                if self.command!="HEAD":self.wfile.write(b)
                return
            except OSError:pass
        return old(self,p)
    L.H.static=static
def main():
    args=sys.argv[1:]
    open(LOG,"w").close()
    log("1 start, Ordner "+HERE)
    log("Wichtig: a-Shell offen lassen, bis BEREIT erscheint.")
    if "--update" in args:
        log("0 Update von "+RAW)
        for line in update_files():log("0   "+line)
        log("0 Update fertig. Falls bb.py selbst NEU war: python3 bb.py neu starten.")
    need=["bumblebee_lab.py","web/memguard.js","web/bbimport.js"]
    miss=[n for n in need if not os.path.exists(os.path.join(HERE,n))]
    if not os.path.exists(os.path.join(HERE,"web","lokal.html")) and not os.path.exists(os.path.join(HERE,"web","lab.html")):miss.append("web/lokal.html")
    if miss:log("FEHLT: "+", ".join(miss)+" - python3 bb.py --update ausfuehren.");return 1
    try:log("3 Icons: "+", ".join(ensure_icons()))
    except Exception as e:log("3 Icons nicht erzeugt: "+repr(e))
    log("4 importiere bumblebee_lab")
    import bumblebee_lab as L
    log("5 import ok, installiere Patches")
    install(L)
    lokal=os.path.exists(os.path.join(HERE,"web","lokal.html"))
    log("6 Startseite: "+("web/lokal.html" if lokal else "web/lab.html (gepatcht)")+" | Build "+build_id())
    log("7 Patches RAM-Autopilot: "+(", ".join(patch_mem(read("web/memguard.js"))[1]) or "keine"))
    url="http://127.0.0.1:%d/reset"%L.PORT if "--update" in args else "http://127.0.0.1:%d/?v=%d"%(L.PORT,int(time.time()))
    try:
        srv=L.serve(L.PORT)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        log("8 Server gestartet: http://127.0.0.1:%d"%L.PORT)
    except OSError as e:
        log("8 Port %d belegt (%s). Ein alter Server laeuft noch. a-Shell beenden (App wegwischen) und neu starten."%(L.PORT,e))
    log("8a Selbsttest: "+selftest(L.PORT))
    if "--nokeep" not in args:
        threading.Thread(target=keepalive,daemon=True).start();log("8b Hintergrund-Ton gestartet (aus mit --nokeep)");time.sleep(2)
    th=threading.Thread(target=heal_bg,daemon=True);th.start();th.join()
    if "--noopen" not in args:
        log("9 vor open: "+url);os.system('open "%s"'%url);log("10 nach open")
    else:
        log("9 Safari: "+url+("  (loescht einmal den alten Cache)" if "--update" in args else ""))
    log("BEREIT: Server laeuft auf Port %d. Fenster offen lassen. Stopp: Strg+C. Log: bb_log.txt, Seite: HomeLab/.debug.log"%L.PORT)
    try:
        while True:time.sleep(5)
    except KeyboardInterrupt:log("Beendet.")
    return 0
if __name__=="__main__":
    try:sys.exit(main())
    except SystemExit:raise
    except BaseException:log("ABBRUCH:\n"+traceback.format_exc()[-800:])
