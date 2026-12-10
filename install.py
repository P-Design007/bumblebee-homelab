import os,sys,glob,json,re,base64,threading,time,shutil,urllib.request,urllib.parse
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
B=os.environ.get("BB_BASE","https://raw.githubusercontent.com/P-Design007/bumblebee-homelab/main/")
PLUS=len(sys.argv)>1 and sys.argv[1]=="plus"
M=[("granite-4.0-350m-q4_k_m.gguf","https://huggingface.co/ibm-granite/granite-4.0-350m-GGUF/resolve/main/granite-4.0-350m-Q4_K_M.gguf",150e6)]
if PLUS:M.append(("llama-3.2-1b-q4_k_m.gguf","https://huggingface.co/bartowski/Llama-3.2-1B-Instruct-GGUF/resolve/main/Llama-3.2-1B-Instruct-Q4_K_M.gguf",600e6))
KEEPM={"granite-4.0-350m-q4_k_m.gguf","llama-3.2-1b-q4_k_m.gguf"}
START="""import os,sys,glob,threading
sys.path.insert(0,os.getcwd())
print("=== BUMBLEBEE v7 START ===")
need=[("web/lab.html",os.path.exists("web/lab.html")),("web/browser.html",os.path.exists("web/browser.html")),("wllama (web/esm)",bool(glob.glob("web/esm/**/*.wasm",recursive=True)) and bool(glob.glob("web/esm/index*.js")))]
for n,o in need:print(("OK     " if o else "FEHLT  ")+n)
if not all(o for n,o in need):print("Installer erneut ausfuehren.");sys.exit(1)
import bumblebee_lab as L,bumblebee_web as G
G.protect(L)
try:s=L.serve(L.PORT)
except OSError:
    print("Port %d belegt: Server laeuft schon. Safari: http://127.0.0.1:%d"%(L.PORT,L.PORT));sys.exit(0)
try:
    g=G.serve();threading.Thread(target=g.serve_forever,daemon=True).start();gw="http://127.0.0.1:%d/browser"%G.PORT
except OSError:gw="(Port %d belegt, Gateway laeuft evtl. schon)"%G.PORT
print("LAUFT: http://127.0.0.1:%d\\nBROWSER: %s\\nSafari oeffnen, Seite zeigt oben 'BUMBLEBEE v7'. Fehler der Seite erscheinen hier als [Seite] ...\\nStopp: Strg+C. Fenster offen lassen, bis 'bereit' in der Seite steht."%(L.PORT,gw))
try:s.serve_forever()
except KeyboardInterrupt:print("Beendet.")
"""
print("=== BUMBLEBEE v7 INSTALLER (Hermes-CLI + Browser) ===")
os.makedirs("web",exist_ok=True)
for n in ("bumblebee_lab.py","bumblebee_web.py","web/lab.html","web/web.js","web/browser.html","web/sw.js"):
    for v in range(3):
        try:
            d=urllib.request.urlopen(B+n+("?v="+str(int(time.time())) if B.startswith("http") else ""),timeout=30).read()
            if n=="web/lab.html":
                d=d.replace(b"BUMBLEBEE v6",b"BUMBLEBEE v7").replace(b"Bumblebee v6",b"Bumblebee v7")
                if b"web.js" not in d:d=d.replace(b"</body>",b'<script src="/web/web.js"></script></body>')
            open(n,"wb").write(d);print("geladen:",n,len(d),"Bytes");break
        except Exception as e:
            print("Versuch",v+1,n,str(e)[:60])
            if v==2:sys.exit("Download fehlgeschlagen: "+n+" (Internet an?)")
open("bumblebee_start.py","w",encoding="utf-8").write(START)
print("\n-- Aufraeumen (nichts wird geloescht, alles kommt nach _archiv) --")
ROOTKEEP={"bumblebee_lab.py","bumblebee_web.py","bumblebee_start.py","install.py","web","HomeLab","_archiv","README.md"}
WEBKEEP={"lab.html","web.js","browser.html","sw.js","esm"}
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
open("README.md","w",encoding="utf-8").write("# BumblebeeInbox\nbumblebee_lab.py = Server (31416), bumblebee_web.py = Web-Gateway und Browser (31417), bumblebee_start.py = Start, web/ = Seiten, *.gguf = Modelle, HomeLab/ = Arbeitsordner, _archiv/ = Altes (loeschbar).\nStart: python3 bumblebee_start.py\n")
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
sys.path.insert(0,os.getcwd());import bumblebee_lab as L,bumblebee_web as G
G.protect(L);G.allow_port(31499);G.allow_port(31498)
s=L.serve(31499);threading.Thread(target=s.serve_forever,daemon=True).start()
g=G.serve(31498);threading.Thread(target=g.serve_forever,daemon=True).start()
class UP(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        b=b'<html><head><title>Hallo Welt</title></head><body><h1>Teststeine</h1><a href="/x">Linktext</a><script>evil()</script></body></html>'
        s.send_response(200);s.send_header("Content-Type","text/html; charset=utf-8");s.send_header("Content-Length",str(len(b)));s.end_headers();s.wfile.write(b)
u=ThreadingHTTPServer(("127.0.0.1",31497),UP);threading.Thread(target=u.serve_forever,daemon=True).start();time.sleep(.5)
U="http://127.0.0.1:31499";GU="http://127.0.0.1:31498";UPU="http://127.0.0.1:31497/";ok=[]
def T(n,f):
    try:r=bool(f())
    except Exception as e:r=False;n+=": "+str(e)[:60]
    ok.append(r);print(("OK     " if r else "FEHLER ")+n)
def post(p,d):
    q=urllib.request.Request(U+p,json.dumps(d).encode(),{"Content-Type":"application/json"})
    try:return json.loads(urllib.request.urlopen(q,timeout=25).read())
    except urllib.error.HTTPError as e:return {"code":e.code}
get=lambda p:json.loads(urllib.request.urlopen(U+p,timeout=5).read())
gj=lambda p:json.loads(urllib.request.urlopen(GU+p,timeout=15).read())
def code(url,h):
    try:return urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=5).status
    except urllib.error.HTTPError as e:return e.code
T("Seite ist v7 mit Web-Erweiterung",lambda:(lambda t:b"BUMBLEBEE v7" in t and b"/web/web.js" in t)(urllib.request.urlopen(U+"/").read()))
T("COOP/COEP (Threads)",lambda:urllib.request.urlopen(U+"/").headers.get("Cross-Origin-Embedder-Policy")=="require-corp")
T("Schreiben/Anhaengen/Lesen",lambda:post("/api/write",{"path":"_t/a.py","content":"print(6*7)"}).get("ok") and post("/api/append",{"path":"_t/n.md","content":"x\n"}).get("ok") and get("/api/read?path=_t/a.py")["content"]=="print(6*7)")
T("Python ausfuehren",lambda:post("/api/run",{"path":"_t/a.py"}).get("output","").strip()=="42")
T("Sprachmemo + Abspielen (Range)",lambda:post("/api/blob",{"path":"inbox/audio/_t.m4a","b64":base64.b64encode(b"ftypM4A "+b"0"*5000).decode()}).get("ok") and urllib.request.urlopen(urllib.request.Request(U+"/api/file?path=inbox/audio/_t.m4a",headers={"Range":"bytes=0-3"})).status==206)
T("Pfadschutz ../",lambda:post("/api/write",{"path":"../evil.txt","content":"x"}).get("code")==400)
for f in ("_t/a.py","_t/n.md","inbox/audio/_t.m4a"):post("/api/delete",{"path":f})
G.ALLOW_PRIVATE=True
T("Gateway erreichbar",lambda:gj("/api/ping").get("ok"))
T("Lesemodus: Titel, Text, Link, ohne Skript",lambda:(lambda r:r["title"]=="Hallo Welt" and "Teststeine" in r["text"] and "evil" not in r["text"] and len(r["links"])==1)(gj("/fetch?url="+urllib.parse.quote(UPU))))
T("Seitenmodus: base-Tag und Sandbox",lambda:(lambda r:(b"<base" in r.read()) and "sandbox" in r.headers.get("Content-Security-Policy",""))(urllib.request.urlopen(GU+"/p?u="+urllib.parse.quote(UPU))))
T("Such-Parser",lambda:(lambda r:len(r)==1 and r[0]["url"]=="https://example.org/a" and r[0]["title"]=="Beispiel Titel")(G.parse_ddg('<a rel="nofollow" class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2Fa&amp;rut=1">Beispiel <b>Titel</b></a><a class="result__snippet" href="x">Snippet</a>')))
G.ALLOW_PRIVATE=False
T("Schutz: lokale Adressen gesperrt",lambda:"gesperrt" in gj("/fetch?url="+urllib.parse.quote(UPU)).get("error",""))
T("Schutz: fremde Herkunft (Server)",lambda:code(U+"/api/ping",{"Origin":"http://evil.example"})==403)
T("Schutz: fremde Herkunft (Gateway)",lambda:code(GU+"/api/ping",{"Origin":"http://evil.example"})==403)
ms=get("/api/models");print("Modelle:",[m["name"]+" "+str(m["mb"])+"MB" for m in ms])
T("Modell(e) kleiner 900 MB",lambda:bool(ms) and all(m["mb"]<900 for m in ms))
if ms:T("Modell-Dateikopf GGUF",lambda:open(ms[0]["name"],"rb").read(4)==b"GGUF")
s.shutdown();s.server_close();g.shutdown();g.server_close();u.shutdown();u.server_close()
print("\nALLES OK - starte Server ..." if all(ok) else "\nPRUEFUNG MIT FEHLERN - starte trotzdem ...")
exec(compile(open("bumblebee_start.py",encoding="utf-8").read(),"bumblebee_start.py","exec"))
