import os,sys,time,hashlib,platform,shutil,traceback,urllib.request,json
HERE=os.getcwd();REP=os.path.join(HERE,"bb_report.txt")
open(REP,"w").close()
def p(*a):
    s=" ".join(str(x) for x in a);print(s);sys.stdout.flush()
    with open(REP,"a",encoding="utf-8") as f:
        f.write(s+"\n");f.flush();os.fsync(f.fileno())
def sec(t,f):
    p("\n== "+t+" ==")
    try:f()
    except BaseException as e:p("FEHLER:",repr(e)[:200],traceback.format_exc()[-300:])
def rd(n):
    with open(os.path.join(HERE,n),"rb") as f:return f.read()
def sysinfo():
    p("python",platform.python_version(),"|",platform.platform())
    p("cwd",HERE,"| home",os.path.expanduser("~"))
    p("env SHORTCUTS =",os.environ.get("SHORTCUTS"))
    try:p("RAM gesamt MB",os.sysconf("SC_PAGE_SIZE")*os.sysconf("SC_PHYS_PAGES")>>20)
    except Exception:p("RAM: nicht lesbar")
    p("frei GB",round(shutil.disk_usage(HERE).free/2**30,1))
    for c in ("open","internalbrowser","curl","pbcopy","jump","pickFolder"):p("befehl",c,"=",shutil.which(c))
    d=os.path.expanduser("~/Documents")
    p("Documents:",sorted(os.listdir(d))[:40] if os.path.isdir(d) else "fehlt")
    for rc in (".profile",".bashrc",".zshrc"):
        for base in (os.path.expanduser("~"),d):
            f=os.path.join(base,rc)
            if os.path.exists(f):p("startdatei",f,os.path.getsize(f),"B:",open(f,errors="replace").read()[:300].replace("\n"," | "))
def files():
    exp=["bb.py","bumblebee_lab.py","bumblebee_web.py","bumblebee_diag.py","bumblebee_app.py","bumblebee_start.py","bumblebee_memo.py","bumblebee_sync.py","install.py","index.html","sw.js","manifest.webmanifest","README.md","web/lab.html","web/memguard.js","web/sw.js","web/web.js","web/bbclient.js","web/chatfix.js","web/livefix.js","web/browser.html"]
    for n in exp:
        f=os.path.join(HERE,n);p(("OK    " if os.path.exists(f) else "FEHLT "),n,os.path.getsize(f) if os.path.exists(f) else "")
    p("Wurzel:",sorted(os.listdir(HERE)))
    w=os.path.join(HERE,"web");p("web:",sorted(os.listdir(w)) if os.path.isdir(w) else "fehlt")
    import glob
    p("esm:",sorted(os.path.relpath(x,HERE) for x in glob.glob(os.path.join(HERE,"web","esm","**","*"),recursive=True) if os.path.isfile(x)))
    p("gguf (Wurzel):",[(x,os.path.getsize(os.path.join(HERE,x))>>20) for x in os.listdir(HERE) if x.lower().endswith(".gguf")])
    a=os.path.join(HERE,"_archiv");p("_archiv:",sorted(os.listdir(a))[-5:] if os.path.isdir(a) else "keiner")
def vergleich():
    rq=urllib.request.Request("https://api.github.com/repos/P-Design007/bumblebee-homelab/git/trees/clean-chat?recursive=1",headers={"User-Agent":"bb"})
    t=json.loads(urllib.request.urlopen(rq,timeout=30).read())["tree"]
    gl=0;an=[];fe=[]
    for e in t:
        if e["type"]!="blob" or e["path"].startswith(("ios/",".github/")):continue
        f=os.path.join(HERE,e["path"])
        if not os.path.isfile(f):fe.append(e["path"]);continue
        d=rd(e["path"])
        if hashlib.sha1(b"blob %d\x00"%len(d)+d).hexdigest()==e["sha"]:gl+=1
        else:an.append(e["path"])
    p("gleich wie clean-chat:",gl);p("anders als clean-chat:",an);p("fehlen lokal:",fe)
def ports():
    import socket
    for q in (31416,31417):
        c=socket.socket();c.settimeout(1);p("port",q,"belegt" if c.connect_ex(("127.0.0.1",q))==0 else "frei");c.close()
def marker():
    h=rd("web/lab.html").decode("utf-8","replace")
    for m in ("BUMBLEBEE v6","BUMBLEBEE v7","<script>","mod=await import(u);","m.mb<=1000","const CAT=[","</head>","/web/memguard.js"):p("lab.html enthaelt",repr(m),h.count(m),"x")
    p("script-Tags:",[x[:60] for x in __import__("re").findall(r"<script[^>]*src=[^>]*>",h)])
    sys.path.insert(0,HERE)
    import bb
    p("Patches lab.html:",bb.patch_lab(h)[1])
    p("Patches memguard:",bb.patch_mem(rd("web/memguard.js").decode("utf-8","replace"))[1])
def logs():
    for n in ("bb_log.txt","HomeLab/.debug.log"):
        f=os.path.join(HERE,n)
        p(n+":");[p("  "+x.rstrip()) for x in (open(f,errors="replace").readlines()[-15:] if os.path.exists(f) else ["(keine Datei)"])]
def srv():
    import threading
    sys.path.insert(0,HERE)
    p("import bb");import bb
    p("import bumblebee_lab");import bumblebee_lab as L
    bb.install(L)
    p("serve 31499");s=L.serve(31499)
    threading.Thread(target=s.serve_forever,daemon=True).start()
    time.sleep(.5)
    for path in ("/api/ping","/","/web/memguard.js","/manifest.webmanifest","/api/esm","/api/models"):
        try:
            r=urllib.request.urlopen("http://127.0.0.1:31499"+path,timeout=10);d=r.read();h=r.headers;n=""
            if path=="/":n=" memguard-Tag:%s BBREADY:%s manifest:%s 3B:%s"%(b"/web/memguard.js" in d,b"BBREADY" in d,b"manifest.webmanifest" in d,b"llama-3.2-3b" in d)
            if path=="/web/memguard.js":n=" lokalesWllama:%s BBREADY:%s"%(b"/web/esm/index.js" in d,b"window.BBREADY" in d)
            p(path,r.status,len(d),"B COOP=%s COEP=%s"%(h.get("Cross-Origin-Opener-Policy"),h.get("Cross-Origin-Embedder-Policy")),n)
        except Exception as e:p(path,"FEHLER",repr(e)[:120])
    s.shutdown();s.server_close();p("server beendet")
p("BUMBLEBEE CHECK v2",time.strftime("%Y-%m-%d %H:%M:%S"),"| Modus:","mit Server-Test" if "server" in sys.argv else "sicher (ohne Server-Test)")
S=[("System",sysinfo),("Dateien",files),("Vergleich mit GitHub (clean-chat)",vergleich),("Ports",ports),("Patch-Pruefung",marker),("Logs",logs)]
if "server" in sys.argv:S.append(("Server-Selbsttest (Port 31499)",srv))
for t,f in S:sec(t,f)
p("\nFERTIG. Bericht: bb_report.txt (cat bb_report.txt)")
