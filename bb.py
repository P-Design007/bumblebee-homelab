import os,sys,time,threading,urllib.parse,traceback,zlib,struct,json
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
def make_silence(path,seconds=600,rate=8000):
    import wave
    w=wave.open(path,"wb");w.setnchannels(1);w.setsampwidth(1);w.setframerate(rate)
    chunk=bytes([128])*rate
    for _ in range(seconds):w.writeframes(chunk)
    w.close()
def keepalive():
    p=os.path.join(HERE,"silence.wav");fails=0
    try:
        if not os.path.exists(p):make_silence(p)
    except Exception as e:
        log("keep: silence.wav nicht erzeugt: "+repr(e));return
    while fails<3:
        t=time.time();log("keep: play silence.wav startet");rc=os.system('play "%s"'%p);dt=time.time()-t
        log("keep: play beendet nach %d s, Code %s"%(dt,rc))
        fails=fails+1 if dt<5 else 0
        time.sleep(1)
    log("keep: aufgegeben (play nicht verfuegbar?)")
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
    if "apple-touch-icon" in h:return h,[]
    if "</head>" in h:return h.replace("</head>",ICON_TAG+"</head>",1),["app-icon"]
    return h,[]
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
def check_esm():
    d=os.path.join(HERE,"web","esm");out=[]
    for n in sorted(os.listdir(d)):
        f=os.path.join(d,n)
        if not os.path.isfile(f):continue
        with open(f,"rb") as fh:h=fh.read(64)
        ok=(h[:4]==b"\0asm") if n.endswith(".wasm") else (len(h)>0 and not h.lstrip().startswith(b"<"))
        out.append("%s %d B %s"%(n,os.path.getsize(f),"ok" if ok else "DEFEKT"))
    return out
def install(L):
    old=L.H.static
    def static(self,p):
        q=urllib.parse.unquote(p)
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
    need=["bumblebee_lab.py","web/memguard.js","web/bbimport.js"]
    miss=[n for n in need if not os.path.exists(os.path.join(HERE,n))]
    if not os.path.exists(os.path.join(HERE,"web","lokal.html")) and not os.path.exists(os.path.join(HERE,"web","lab.html")):miss.append("web/lokal.html")
    if miss:log("FEHLT: "+", ".join(miss)+" - Download-Befehl erneut ausfuehren.");return 1
    if not os.path.isdir(os.path.join(HERE,"web","esm")):log("FEHLT: web/esm (wllama).");return 1
    log("2 wllama-Dateien: "+"; ".join(check_esm()))
    try:log("3 Icons: "+", ".join(ensure_icons()))
    except Exception as e:log("3 Icons nicht erzeugt: "+repr(e))
    log("4 importiere bumblebee_lab")
    import bumblebee_lab as L
    log("5 import ok, installiere Patches")
    install(L)
    lokal=os.path.exists(os.path.join(HERE,"web","lokal.html"))
    log("6 Startseite: "+("web/lokal.html" if lokal else "web/lab.html (gepatcht)")+" | alt: /web/lab.html")
    log("7 Patches RAM-Autopilot: "+(", ".join(patch_mem(read("web/memguard.js"))[1]) or "keine"))
    url="http://127.0.0.1:%d/?v=%d"%(L.PORT,int(time.time()))
    try:
        srv=L.serve(L.PORT)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        log("8 Server laeuft: http://127.0.0.1:%d"%L.PORT)
    except OSError as e:
        log("8 Port %d belegt (%s). a-Shell neu starten, damit die Patches gelten."%(L.PORT,e))
    if "--keep" in args:
        threading.Thread(target=keepalive,daemon=True).start();log("8b Hintergrund-Ton gestartet (--keep)")
    if "--open" in args:
        log("9 vor open");os.system('open "%s"'%url);log("10 nach open")
    else:
        log("9 Safari: "+url+"  (automatisch mit: python3 bb.py --open)")
    log("Fenster offen lassen. Stopp: Strg+C. Log: bb_log.txt, Seite: HomeLab/.debug.log")
    try:
        while True:time.sleep(5)
    except KeyboardInterrupt:log("Beendet.")
    return 0
if __name__=="__main__":
    try:sys.exit(main())
    except SystemExit:raise
    except BaseException:log("ABBRUCH:\n"+traceback.format_exc()[-800:])
