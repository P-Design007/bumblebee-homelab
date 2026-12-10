import os,sys,glob,json,re,base64,threading,time,shutil,urllib.request,urllib.parse
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
B=os.environ.get("BB_BASE","https://raw.githubusercontent.com/P-Design007/bumblebee-homelab/main/")
PLUS=len(sys.argv)>1 and sys.argv[1]=="plus"
M=[("granite-4.0-350m-q4_k_m.gguf","https://huggingface.co/ibm-granite/granite-4.0-350m-GGUF/resolve/main/granite-4.0-350m-Q4_K_M.gguf",150e6)]
if PLUS:M.append(("llama-3.2-1b-q4_k_m.gguf","https://huggingface.co/bartowski/Llama-3.2-1B-Instruct-GGUF/resolve/main/Llama-3.2-1B-Instruct-Q4_K_M.gguf",600e6))
KEEPM={"granite-4.0-350m-q4_k_m.gguf","llama-3.2-1b-q4_k_m.gguf"}
START="""import os,sys,glob
sys.path.insert(0,os.getcwd())
print("=== BUMBLEBEE v9 START ===")
need=[("web/lab.html",os.path.exists("web/lab.html")),("web/browser.html",os.path.exists("web/browser.html")),("wllama (web/esm)",bool(glob.glob("web/esm/**/*.wasm",recursive=True)) and bool(glob.glob("web/esm/index*.js")))]
for n,o in need:print(("OK     " if o else "FEHLT  ")+n)
if not all(o for n,o in need):print("Installer erneut ausfuehren: python3 install.py");sys.exit(1)
import bumblebee_lab as L,bumblebee_web as G,bumblebee_diag as D,bumblebee_app as A
G.protect(L)
A.run(L,G,D)  # startet D.supervise (Waechter) und oeffnet den eingebauten a-Shell-Browser
"""
FALLBACK=b"await (async(u,o)=>{try{return await W.loadModelFromUrl(u,o)}catch(e){const f={'granite-4.0-350m-q4_k_m.gguf':HF1,'llama-3.2-1b-q4_k_m.gguf':HF2}[m.n];if(!f||u===f)throw e;LOG('Lokal gescheitert: '+e.message);pr('s','Server nicht erreichbar, lade von Hugging Face ...');return await W.loadModelFromUrl(f,o)}})("
print("=== BUMBLEBEE v9 INSTALLER (eingebauter Browser + Waechter + Deutsch-Chat) ===")
os.makedirs("web",exist_ok=True)
for n in ("bumblebee_lab.py","bumblebee_web.py","bumblebee_diag.py","bumblebee_app.py","web/lab.html","web/web.js","web/bbclient.js","web/bbclient.ts","web/chatfix.js","web/browser.html","web/sw.js"):
    for v in range(3):
        try:
            d=urllib.request.urlopen(B+n+("?v="+str(int(time.time())) if B.startswith("http") else ""),timeout=30).read()
            if n=="web/lab.html":
                d=d.replace(b"BUMBLEBEE v6",b"BUMBLEBEE v7").replace(b"Bumblebee v6",b"Bumblebee v7")
                if b"/web/web.js" not in d:d=d.replace(b"</body>",b'<script src="/web/web.js"></script></body>')
                if b"/web/bbclient.js" not in d:d=d.replace(b"</body>",b'<script src="/web/bbclient.js"></script></body>')
                if b"/web/chatfix.js" not in d:d=d.replace(b"</body>",b'<script src="/web/chatfix.js"></script></body>')
                if b"Hugging Face ..." not in d:d=d.replace(b"await W.loadModelFromUrl(",FALLBACK,1)
            open(n,"wb").write(d);print("geladen:",n,len(d),"Bytes");break
        except Exception as e:
            print("Versuch",v+1,n,str(e)[:60])
            if v==2:sys.exit("Download fehlgeschlagen: "+n+" (Internet an?)")
open("bumblebee_start.py","w",encoding="utf-8").write(START)
print("\n-- Aufraeumen (nichts wird geloescht, alles kommt nach _archiv) --")
ROOTKEEP={"bumblebee_lab.py","bumblebee_web.py","bumblebee_diag.py","bumblebee_app.py","bumblebee_start.py","install.py","web","HomeLab","_archiv","README.md"}
WEBKEEP={"lab.html","web.js","bbclient.js","bbclient.ts","chatfix.js","browser.html","sw.js","esm"}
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
open("README.md","w",encoding="utf-8").write("# BumblebeeInbox\nbumblebee_lab.py = Server (31416), bumblebee_web.py = Web-Gateway und Browser (31417), bumblebee_app.py = Start im eingebauten a-Shell-Browser, bumblebee_diag.py = Diagnose und Waechter, bumblebee_start.py = Start, web/ = Seiten (bbclient.ts = TypeScript-Quelle, bbclient.js = daraus erzeugt, chatfix.js = Deutsch-Chat), *.gguf = Modelle, HomeLab/ = Arbeitsordner, _archiv/ = Altes (loeschbar).\nStart: python3 bumblebee_start.py   Diagnose: python3 bumblebee_diag.py\n")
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
print("\n-- Diagnose und Selbsttest --")
sys.path.insert(0,os.getcwd());import bumblebee_diag as D
D.main(True)
print("\nStarte Server mit Waechter und eingebautem Browser ...")
exec(compile(open("bumblebee_start.py",encoding="utf-8").read(),"bumblebee_start.py","exec"))
