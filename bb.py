import os,sys,time,threading,urllib.parse,traceback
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
HEAD_TAG='<link rel="manifest" href="/manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Bumblebee">'
HF="https://huggingface.co/"
CAT_JS=("[{n:'granite-4.0-1b-q4_k_m.gguf',mb:1045,u:'"+HF+"ibm-granite/granite-4.0-1b-GGUF/resolve/main/granite-4.0-1b-Q4_K_M.gguf',note:'Code und Deutsch'},"
        "{n:'qwen2.5-coder-1.5b-q4_k_m.gguf',mb:986,u:'"+HF+"bartowski/Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/main/Qwen2.5-Coder-1.5B-Instruct-Q4_K_M.gguf',note:'Code'},"
        "{n:'llama-3.2-3b-q4_k_m.gguf',mb:1926,u:'"+HF+"bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q4_K_M.gguf',note:'3B, Deutsch, kann Safari beenden'}]")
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
        if q=="/" and os.path.exists(os.path.join(HERE,"web","lokal.html")):
            return old(self,"/web/lokal.html")
        if q=="/":q="/web/lab.html"
        if q in("/web/lab.html","/web/memguard.js"):
            try:
                h,_=(patch_lab if q.endswith("lab.html") else patch_mem)(read(q[1:]))
                b=h.encode("utf-8")
                self.heads(200,("text/html; charset=utf-8" if q.endswith("html") else "text/javascript"),len(b))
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
    log("3 importiere bumblebee_lab")
    import bumblebee_lab as L
    log("4 import ok, installiere Patches")
    install(L)
    lokal=os.path.exists(os.path.join(HERE,"web","lokal.html"))
    log("5 Startseite: "+("web/lokal.html" if lokal else "web/lab.html (gepatcht)")+" | alt: /web/lab.html")
    if os.path.exists(os.path.join(HERE,"web","lab.html")):log("6 Patches lab.html: "+(", ".join(patch_lab(read("web/lab.html"))[1]) or "keine"))
    log("7 Patches RAM-Autopilot: "+(", ".join(patch_mem(read("web/memguard.js"))[1]) or "keine"))
    url="http://127.0.0.1:%d/?v=%d"%(L.PORT,int(time.time()))
    try:
        srv=L.serve(L.PORT)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        log("8 Server laeuft: http://127.0.0.1:%d"%L.PORT)
    except OSError as e:
        log("8 Port %d belegt (%s). a-Shell neu starten, damit die Patches gelten."%(L.PORT,e))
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
