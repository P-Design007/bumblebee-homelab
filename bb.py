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
URL_TAG='<script src="/web/memguard.js"></script>\n'
HEAD_TAG='<link rel="manifest" href="/manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Bumblebee">'
HF="https://huggingface.co/bartowski/"
CAT=("{n:'qwen2.5-coder-1.5b-q4_k_m.gguf',mb:940,u:'"+HF+"Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/main/Qwen2.5-Coder-1.5B-Instruct-Q4_K_M.gguf',note:'Code, Deutsch ok'},"
     "{n:'llama-3.2-3b-q4_k_m.gguf',mb:1926,u:'"+HF+"Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q4_K_M.gguf',note:'3B, kann Safari beenden'},")
def patch_lab(h):
    done=[]
    def sub(name,a,b,count=1):
        nonlocal h
        if a in h:h=h.replace(a,b,count);done.append(name)
    sub("memguard",'<script>',URL_TAG+'<script>')
    sub("wllama-warten","mod=await import(u);","mod=await import(u);if(window.BBREADY)await window.BBREADY;")
    sub("lokale-modelle-bis-4GB","m.mb<=1000","m.mb<=4000")
    sub("katalog","const CAT=[","const CAT=["+CAT)
    sub("app-icon","</head>",HEAD_TAG+"</head>")
    return h,done
def patch_mem(h):
    import re
    done=[]
    a="import(CDN + 'index.js')"
    if a in h:h=h.replace(a,"import('/web/esm/index.js').catch(() => import(CDN + 'index.js'))",1);done.append("lokales-wllama")
    h2=re.sub(r"\(async \(\) => \{(\s*)let mod;",lambda m:"window.BBREADY = (async () => {"+m.group(1)+"let mod;",h,count=1)
    if h2!=h:h=h2;done.append("BBREADY")
    return h,done
def read(rel):
    with open(os.path.join(HERE,rel),encoding="utf-8") as f:return f.read()
def install(L):
    old=L.H.static
    def static(self,p):
        q=urllib.parse.unquote(p)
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
    need=["bumblebee_lab.py","web/lab.html","web/memguard.js"]
    miss=[n for n in need if not os.path.exists(os.path.join(HERE,n))]
    if miss:log("FEHLT: "+", ".join(miss)+" - Installer erneut ausfuehren.");return 1
    if not os.path.isdir(os.path.join(HERE,"web","esm")):log("FEHLT: web/esm (wllama).");return 1
    log("2 Dateien da, importiere bumblebee_lab")
    import bumblebee_lab as L
    log("3 import ok, installiere Patches")
    install(L)
    log("4 Patches Seite: "+(", ".join(patch_lab(read("web/lab.html"))[1]) or "keine"))
    log("5 Patches RAM-Autopilot: "+(", ".join(patch_mem(read("web/memguard.js"))[1]) or "keine"))
    url="http://127.0.0.1:%d/?v=%d"%(L.PORT,int(time.time()))
    try:
        srv=L.serve(L.PORT)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        log("6 Server laeuft: http://127.0.0.1:%d"%L.PORT)
    except OSError as e:
        log("6 Port %d belegt (%s). Alter Server laeuft noch, a-Shell neu starten, damit die Patches gelten."%(L.PORT,e))
    if "--open" in args:
        log("7 vor open");os.system('open "%s"'%url);log("8 nach open")
    else:
        log("7 Safari: "+url+"  (automatisch mit: python3 bb.py --open)")
    log("Fenster offen lassen. Stopp: Strg+C. Log: bb_log.txt")
    try:
        while True:time.sleep(5)
    except KeyboardInterrupt:log("Beendet.")
    return 0
if __name__=="__main__":
    try:sys.exit(main())
    except SystemExit:raise
    except BaseException:log("ABBRUCH:\n"+traceback.format_exc()[-800:])
