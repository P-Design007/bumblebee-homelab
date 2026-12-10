import os,sys,glob,json,re,base64,threading,time,shutil,urllib.request
B=os.environ.get("BB_BASE","https://raw.githubusercontent.com/P-Design007/bumblebee-homelab/main/")
print("=== BUMBLEBEE v5 INSTALLER ===")
os.makedirs("web",exist_ok=True)
for n in ("bumblebee_lab.py","bumblebee_start.py","web/lab.html","web/sw.js"):
    for v in range(3):
        try:
            d=urllib.request.urlopen(B+n+("?v="+str(int(time.time())) if B.startswith("http") else ""),timeout=30).read();open(n,"wb").write(d);print("geladen:",n,len(d),"Bytes");break
        except Exception as e:
            print("Versuch",v+1,n,str(e)[:60])
            if v==2:sys.exit("Download fehlgeschlagen: "+n+" (Internet an?)")
for old in ("bumblebee_lab_plus.py","web/plus.js"):
    if os.path.exists(old):os.remove(old)
for g in glob.glob("*[lL][fF][mM]*.gguf"):os.remove(g);print("LFM entfernt:",g)
def find_bg():
    c=[p for p in glob.glob("web/*.*")+glob.glob("*.*") if p.lower().endswith((".jpg",".jpeg",".png",".webp")) and os.path.basename(p)!="bg.jpg" and os.path.getsize(p)>30000]
    c.sort(key=lambda p:(0 if re.search(r"bumble|bee|bg|hinter|back",os.path.basename(p),re.I) else 1,-os.path.getsize(p)))
    if c:return open(c[0],"rb").read(),c[0]
    best,src=b"",""
    for h in glob.glob("web/*.html*")+glob.glob("web/*.bak")+glob.glob("*.bak")+glob.glob("*.html"):
        if h.endswith("lab.html"):continue
        try:t=open(h,encoding="utf-8",errors="ignore").read()
        except Exception:continue
        for m in re.finditer(r"data:image/(?:jpeg|jpg|png|webp);base64,([A-Za-z0-9+/=]{30000,})",t):
            try:b=base64.b64decode(m.group(1))
            except Exception:continue
            if len(b)>len(best):best,src=b,h
    return (best,src) if best else (None,None)
if not os.path.exists("web/bg.jpg"):
    b,s=find_bg()
    if b:open("web/bg.jpg","wb").write(b);print("Hintergrundfoto uebernommen aus",s,"(%d KB)"%(len(b)//1024))
    else:print("Kein Foto gefunden. In der Seite: EINSTELL. > HINTERGRUNDFOTO waehlen.")
mk=[p for p in (os.path.expanduser("~/Library/node_modules/marked/lib/marked.umd.js"),os.path.expanduser("~/Library/node_modules/marked/marked.min.js")) if os.path.exists(p)]
if mk and not os.path.exists("web/marked.js"):shutil.copy(mk[0],"web/marked.js");print("Markdown-Anzeige aktiv")
if not (glob.glob("web/esm/**/*.wasm",recursive=True) and glob.glob("web/esm/index*.js")):print("WARNUNG: wllama fehlt in web/esm (Modell-Engine). Bitte melden.")
sys.path.insert(0,os.getcwd());import bumblebee_lab as L
s=L.serve(31499);threading.Thread(target=s.serve_forever,daemon=True).start();time.sleep(.5);U="http://127.0.0.1:31499";ok=[]
def T(n,f):
    try:r=bool(f())
    except Exception as e:r=False;n+=": "+str(e)[:60]
    ok.append(r);print(("OK     " if r else "FEHLER ")+n)
def post(p,d):
    q=urllib.request.Request(U+p,json.dumps(d).encode(),{"Content-Type":"application/json"})
    try:return json.loads(urllib.request.urlopen(q,timeout=25).read())
    except urllib.error.HTTPError as e:return {"code":e.code}
get=lambda p:json.loads(urllib.request.urlopen(U+p,timeout=5).read())
T("Seite + COOP/COEP",lambda:urllib.request.urlopen(U+"/").headers.get("Cross-Origin-Embedder-Policy")=="require-corp")
T("Seite ist v5",lambda:b"Bumblebee v5" in urllib.request.urlopen(U+"/").read())
T("Service Worker",lambda:urllib.request.urlopen(U+"/sw.js").headers.get("Service-Worker-Allowed")=="/")
T("Schreiben/Anhaengen/Lesen",lambda:post("/api/write",{"path":"_t/a.py","content":"print(6*7)"}).get("ok") and post("/api/append",{"path":"_t/n.md","content":"Zebrafink\n"}).get("ok") and get("/api/read?path=_t/a.py")["content"]=="print(6*7)")
T("Python ausfuehren",lambda:post("/api/run",{"path":"_t/a.py"}).get("output","").strip()=="42")
T("Sprachmemo + Abspielen (Range)",lambda:post("/api/blob",{"path":"inbox/audio/_t.m4a","b64":base64.b64encode(b"ftypM4A "+b"0"*5000).decode()}).get("ok") and urllib.request.urlopen(urllib.request.Request(U+"/api/file?path=inbox/audio/_t.m4a",headers={"Range":"bytes=0-3"})).status==206)
T("Pfadschutz ../",lambda:post("/api/write",{"path":"../evil.txt","content":"x"}).get("code")==400)
T("Diagnose-Schnittstelle",lambda:get("/api/diag").get("version")==5)
for f in ("_t/a.py","_t/n.md","inbox/audio/_t.m4a"):post("/api/delete",{"path":f})
s.shutdown();s.server_close()
print("\nALLES OK - starte Server ..." if all(ok) else "\nPRUEFUNG MIT FEHLERN - starte trotzdem ...")
exec(compile(open("bumblebee_start.py",encoding="utf-8").read(),"bumblebee_start.py","exec"))
