import os,sys,glob,json,re,base64,threading,time,shutil,urllib.request
B=os.environ.get("BB_BASE","https://raw.githubusercontent.com/P-Design007/bumblebee-homelab/main/")
PLUS=len(sys.argv)>1 and sys.argv[1]=="plus"
M=[("granite-4.0-350m-q4_k_m.gguf","https://huggingface.co/ibm-granite/granite-4.0-350m-GGUF/resolve/main/granite-4.0-350m-Q4_K_M.gguf",150e6)]
if PLUS:M.append(("llama-3.2-1b-q4_k_m.gguf","https://huggingface.co/bartowski/Llama-3.2-1B-Instruct-GGUF/resolve/main/Llama-3.2-1B-Instruct-Q4_K_M.gguf",600e6))
KEEPM={"granite-4.0-350m-q4_k_m.gguf","llama-3.2-1b-q4_k_m.gguf"}
START="""import os,sys,glob
sys.path.insert(0,os.getcwd())
print("=== BUMBLEBEE v6 START ===")
need=[("web/lab.html",os.path.exists("web/lab.html")),("wllama (web/esm)",bool(glob.glob("web/esm/**/*.wasm",recursive=True)) and bool(glob.glob("web/esm/index*.js")))]
for n,o in need:print(("OK     " if o else "FEHLT  ")+n)
if not all(o for n,o in need):print("Installer erneut ausfuehren.");sys.exit(1)
import bumblebee_lab as L
try:s=L.serve(L.PORT)
except OSError:
    print("Port %d belegt: Server laeuft schon. Safari: http://127.0.0.1:%d"%(L.PORT,L.PORT));sys.exit(0)
print("LAUFT: http://127.0.0.1:%d\\nSafari oeffnen, Seite zeigt oben 'BUMBLEBEE v6'. Fehler der Seite erscheinen hier als [Seite] ...\\nStopp: Strg+C. Fenster offen lassen, bis 'bereit' in der Seite steht."%L.PORT)
try:s.serve_forever()
except KeyboardInterrupt:print("Beendet.")
"""
print("=== BUMBLEBEE v6 INSTALLER (Hermes-CLI) ===")
os.makedirs("web",exist_ok=True)
for n in ("bumblebee_lab.py","web/lab.html","web/sw.js"):
    for v in range(3):
        try:
            d=urllib.request.urlopen(B+n+("?v="+str(int(time.time())) if B.startswith("http") else ""),timeout=30).read();open(n,"wb").write(d);print("geladen:",n,len(d),"Bytes");break
        except Exception as e:
            print("Versuch",v+1,n,str(e)[:60])
            if v==2:sys.exit("Download fehlgeschlagen: "+n+" (Internet an?)")
open("bumblebee_start.py","w",encoding="utf-8").write(START)
print("\n-- Aufraeumen (nichts wird geloescht, alles kommt nach _archiv) --")
ROOTKEEP={"bumblebee_lab.py","bumblebee_start.py","install.py","web","HomeLab","_archiv","README.md"}
WEBKEEP={"lab.html","sw.js","esm"}
A=os.path.join("_archiv",time.strftime("%Y%m%d-%H%M"));moved=[]
def mv(src,dd):
    os.makedirs(dd,exist_ok=True);d=os.path.join(dd,os.path.basename(src))
    if os.path.exists(d):d+="."+str(int(time.time()))
    shutil.move(src,d);moved.append((src,d));print("  ->",d)
for n in sorted(os.listdir(".")):
    if n=="__pycache__":shutil.rmtree(n,ignore_errors=True);continue
    if n.startswith(".") or n in ROOTKEEP or n in KEEPM:continue
    try:mv(n,os.path.join(A,"gguf") if n.lower().endswith((".gguf",".gguf.part")) else A)
    except Exception as e:print("  uebersprungen",n,str(e)[:50])
for n in sorted(os.listdir("web")):
    if n.startswith(".") or n in WEBKEEP:continue
    try:mv(os.path.join("web",n),os.path.join(A,"web"))
    except Exception as e:print("  uebersprungen",n,str(e)[:50])
print("Verschoben:",len(moved),"Eintraege" if moved else "- Ordner war schon sauber")
if moved:print("Endgueltig loeschen (erst wenn alles laeuft):  rm -r _archiv")
open("README.md","w",encoding="utf-8").write("# BumblebeeInbox\nbumblebee_lab.py = Server, bumblebee_start.py = Start, web/ = Seite, *.gguf = Modelle, HomeLab/ = Arbeitsordner des Agenten, _archiv/ = Altes (loeschbar).\nStart: python3 bumblebee_start.py\n")
print("\n-- Modell --")
for n,u,mn in M:
    if os.path.exists(n) and os.path.getsize(n)>mn:print("vorhanden:",n,"%d MB"%(os.path.getsize(n)>>20));continue
    try:
        r=urllib.request.urlopen(u,timeout=30);t=int(r.headers.get("Content-Length",0));d=0
        with open(n+".part","wb") as f:
            while True:
                c=r.read(1<<20)
                if not c:break
                f.write(c);d+=len(c);print("\r%s %d von %d MB"%(n,d>>20,t>>20),end="",flush=True)
        os.replace(n+".part",n);print("\nfertig:",n)
    except Exception as e:print("\nDownload fehlgeschlagen:",n,str(e)[:80],"(Internet an? Die Seite kann es auch selbst laden.)")
if not (glob.glob("web/esm/**/*.wasm",recursive=True) and glob.glob("web/esm/index*.js")):print("WARNUNG: wllama fehlt in web/esm (Modell-Engine). Bitte melden.")
print("\n-- Selbsttest --")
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
T("Seite ist v6 (Hermes-CLI)",lambda:b"BUMBLEBEE v6" in urllib.request.urlopen(U+"/").read())
T("COOP/COEP (Threads)",lambda:urllib.request.urlopen(U+"/").headers.get("Cross-Origin-Embedder-Policy")=="require-corp")
T("Schreiben/Anhaengen/Lesen",lambda:post("/api/write",{"path":"_t/a.py","content":"print(6*7)"}).get("ok") and post("/api/append",{"path":"_t/n.md","content":"x\n"}).get("ok") and get("/api/read?path=_t/a.py")["content"]=="print(6*7)")
T("Python ausfuehren",lambda:post("/api/run",{"path":"_t/a.py"}).get("output","").strip()=="42")
T("Sprachmemo + Abspielen (Range)",lambda:post("/api/blob",{"path":"inbox/audio/_t.m4a","b64":base64.b64encode(b"ftypM4A "+b"0"*5000).decode()}).get("ok") and urllib.request.urlopen(urllib.request.Request(U+"/api/file?path=inbox/audio/_t.m4a",headers={"Range":"bytes=0-3"})).status==206)
T("Pfadschutz ../",lambda:post("/api/write",{"path":"../evil.txt","content":"x"}).get("code")==400)
T("Diagnose-Schnittstelle",lambda:get("/api/diag").get("version")==5)
for f in ("_t/a.py","_t/n.md","inbox/audio/_t.m4a"):post("/api/delete",{"path":f})
ms=get("/api/models");print("Modelle:",[m["name"]+" "+str(m["mb"])+"MB" for m in ms])
T("Modell(e) kleiner 900 MB",lambda:bool(ms) and all(m["mb"]<900 for m in ms))
if ms:T("Modell-Dateikopf GGUF",lambda:open(ms[0]["name"],"rb").read(4)==b"GGUF")
s.shutdown();s.server_close()
print("\nALLES OK - starte Server ..." if all(ok) else "\nPRUEFUNG MIT FEHLERN - starte trotzdem ...")
exec(compile(open("bumblebee_start.py",encoding="utf-8").read(),"bumblebee_start.py","exec"))
