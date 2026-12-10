import os,sys,socket,time,glob,shutil,threading,json
CHAT=31416;GWP=31417;MAXMB=900
R=[]
def add(ok,name,detail="",fix="",warn=False):
    R.append((ok,warn,name,fix));print(("OK     " if ok else ("HINWEIS" if warn else "PROBLEM"))+" "+name+((" - "+detail) if detail else ""))
    if not ok and fix:print("          Loesung: "+fix)
def http(port,path,host=None,origin=None,rng=None,timeout=4):
    s=socket.create_connection(("127.0.0.1",port),timeout=timeout)
    h="GET %s HTTP/1.1\r\nHost: %s\r\nConnection: close\r\n"%(path,host or "127.0.0.1:%d"%port)
    if origin:h+="Origin: %s\r\n"%origin
    if rng:h+="Range: %s\r\n"%rng
    s.sendall((h+"\r\n").encode());s.settimeout(timeout);buf=b""
    while len(buf)<600000:
        try:c=s.recv(65536)
        except socket.timeout:break
        if not c:break
        buf+=c
    s.close();head,_,body=buf.partition(b"\r\n\r\n");ls=head.decode("latin-1").split("\r\n")
    code=int(ls[0].split()[1]) if ls and len(ls[0].split())>1 else 0
    return code,{k.lower():v.strip() for k,v in (l.split(":",1) for l in ls[1:] if ":" in l)},body
def post(port,path,obj,timeout=6):
    body=json.dumps(obj).encode()
    s=socket.create_connection(("127.0.0.1",port),timeout=timeout)
    s.sendall(("POST %s HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nConnection: close\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n"%(path,port,len(body))).encode()+body)
    s.settimeout(timeout);buf=b""
    while True:
        try:c=s.recv(65536)
        except socket.timeout:break
        if not c:break
        buf+=c
    s.close();head,_,b=buf.partition(b"\r\n\r\n");code=int(head.split()[1]) if head else 0
    try:return code,json.loads(b or b"{}")
    except Exception:return code,{}
def alive(port):
    try:return http(port,"/api/ping",timeout=2)[0]==200
    except Exception:return False
def _stop(s):
    t=threading.Thread(target=lambda:(s.shutdown(),s.server_close()),daemon=True);t.start();t.join(2)
def supervise(L,G):
    def start(m,p):
        s=m.serve(p);threading.Thread(target=s.serve_forever,daemon=True).start();return s
    try:srv=start(L,L.PORT)
    except OSError:
        print("Port %d belegt: Der Server laeuft schon. Safari: http://127.0.0.1:%d"%(L.PORT,L.PORT));return False
    try:gw=start(G,G.PORT)
    except OSError:gw=None;print("Port %d belegt: Gateway laeuft evtl. schon."%G.PORT)
    print("LAUFT: http://127.0.0.1:%d\nBROWSER: http://127.0.0.1:%d/browser\nWaechter aktiv: toter Server wird automatisch neu gestartet.\nStopp: Strg+C."%(L.PORT,G.PORT))
    try:
        while True:
            time.sleep(4)
            for name,mod,port in (("Server",L,L.PORT),("Gateway",G,G.PORT)):
                cur=srv if mod is L else gw
                if cur is None or alive(port):continue
                print(time.strftime("%H:%M:%S"),name,"antwortet nicht mehr - starte neu ...");_stop(cur)
                for i in range(6):
                    try:
                        n=start(mod,port)
                        if mod is L:srv=n
                        else:gw=n
                        print(name,"neu gestartet");break
                    except OSError:time.sleep(1)
    except KeyboardInterrupt:print("Beendet.")
    return True
def has(p,m):
    try:return m in open(p,encoding="utf-8",errors="ignore").read()
    except Exception:return False
def checks(port,gport,label):
    base="http://127.0.0.1:%d"%port
    c,h,b=http(port,"/")
    add(c==200 and b"BUMBLEBEE v7" in b,label+": Seite wird geliefert",("HTTP %d"%c)+("" if b"BUMBLEBEE v7" in b else ", aber nicht v7"),"python3 install.py")
    add(h.get("cross-origin-embedder-policy")=="require-corp" and h.get("cross-origin-opener-policy")=="same-origin",label+": Threads-Header (COOP/COEP)","","python3 install.py")
    c,h,b=http(port,"/web/esm/index.js")
    add(c==200 and "javascript" in h.get("content-type",""),label+": wllama-Skript","HTTP %d, %s"%(c,h.get("content-type","?")),"python3 install.py")
    try:
        import json as J
        es=J.loads(http(port,"/api/esm")[2] or b"[]");w=[x for x in es if x.endswith(".wasm")]
        if w:
            c,h,b=http(port,w[0],rng="bytes=0-3")
            add(c in(200,206) and "wasm" in h.get("content-type","") and b[:4]==b"\0asm",label+": wasm-Datei richtig geliefert","HTTP %d, %s"%(c,h.get("content-type","?")),"python3 install.py")
        else:add(False,label+": keine wasm-Dateien","","python3 install.py")
        ms=J.loads(http(port,"/api/models")[2] or b"[]")
        if ms:
            c,h,b=http(port,"/"+ms[0]["name"],rng="bytes=0-3")
            add(c==206 and b[:4]==b"GGUF",label+": Modell per Range lesbar",ms[0]["name"]+" HTTP %d"%c,"python3 install.py")
    except Exception as e:add(False,label+": API-Pruefung","%s"%str(e)[:60],"python3 bumblebee_start.py neu starten")
    c1,j1=post(port,"/api/write",{"path":"_diag/a.py","content":"print(6*7)"});c2,j2=post(port,"/api/append",{"path":"_diag/n.md","content":"x\n"})
    try:rd=json.loads(http(port,"/api/read?path=_diag/a.py")[2] or b"{}")
    except Exception:rd={}
    add(bool(j1.get("ok") and j2.get("ok") and rd.get("content")=="print(6*7)"),label+": Dateien schreiben, anhaengen, lesen","","python3 bumblebee_start.py neu starten")
    c,j=post(port,"/api/run",{"path":"_diag/a.py"});add(j.get("output","").strip()=="42",label+": Python ausfuehren","","python3 install.py")
    c,j=post(port,"/api/write",{"path":"../evil.txt","content":"x"});add(c==400,label+": Pfadschutz","HTTP %d"%c,"python3 install.py")
    post(port,"/api/delete",{"path":"_diag/a.py"});post(port,"/api/delete",{"path":"_diag/n.md"})
    c,h,b=http(gport,"/fetch?url=http%%3A%%2F%%2F127.0.0.1%%3A%d%%2F"%port);add(b"gesperrt" in b,label+": Gateway sperrt lokale Adressen","","python3 install.py")
    c,h,b=http(port,"/api/ping",origin="http://127.0.0.1:%d"%CHAT);add(c==200,label+": eigene Seite darf zugreifen","HTTP %d"%c,"python3 install.py")
    c,h,b=http(port,"/api/ping",host="localhost:%d"%port);add(c==200,label+": Adresse localhost funktioniert","HTTP %d"%c,"",warn=True)
    c,h,b=http(port,"/api/ping",origin="http://evil.example");add(c==403,label+": fremde Webseiten werden blockiert","HTTP %d"%c,"python3 install.py (Schutz fehlt)")
    c,h,b=http(gport,"/api/ping",origin="http://127.0.0.1:%d"%CHAT)
    add(c==200 and h.get("access-control-allow-origin")=="http://127.0.0.1:%d"%CHAT,label+": Gateway antwortet dem Chat (CORS)","HTTP %d"%c,"python3 install.py")
    c,h,b=http(gport,"/browser");add(c==200 and b"Bumblebee Browser" in b,label+": Browser-Seite","HTTP %d"%c,"python3 install.py")
def main(pre=False):
    print("=== BUMBLEBEE DIAGNOSE ===")
    print("Python",sys.version.split()[0],"| Ordner:",os.getcwd())
    free=shutil.disk_usage(".").free/2**30;add(free>1,"Freier Speicher","%.1f GB"%free,"Speicher freigeben (rm -r _archiv)")
    ph=[os.path.join(d,f) for d,ds,fs in os.walk(".") for f in fs if f.startswith(".") and f.endswith(".icloud") and "_archiv" not in d]
    add(not ph,"Keine iCloud-Platzhalter","%d nicht geladene Dateien: %s"%(len(ph),", ".join(ph[:3])) if ph else "","Dateien-App: Ordner oeffnen, Dateien antippen (laden), dann erneut pruefen")
    for p,m in (("bumblebee_lab.py","def serve"),("bumblebee_web.py","def protect"),("bumblebee_diag.py","def supervise"),("web/lab.html","BUMBLEBEE v7"),("web/web.js","web_fetch"),("web/browser.html","Bumblebee Browser"),("web/sw.js","addEventListener")):
        add(os.path.isfile(p) and has(p,m),"Datei "+p,"" if os.path.isfile(p) else "fehlt","python3 install.py")
    add(has("web/lab.html","Hugging Face ..."),"Chat-Seite mit Modell-Ausweichweg","","python3 install.py",warn=True)
    add(has("bumblebee_start.py","supervise"),"Start-Skript mit Waechter","","python3 install.py")
    gg=[(f,os.path.getsize(f)>>20) for f in glob.glob("*.gguf")]
    add(bool(gg),"Modell vorhanden",", ".join("%s %d MB"%x for x in gg),"python3 install.py")
    for f,mb in gg:
        add(mb<MAXMB,"Modell unter %d MB: %s"%(MAXMB,f),"%d MB"%mb,"mv %s _archiv/"%f)
        add(open(f,"rb").read(4)==b"GGUF","Modell-Dateikopf: "+f,"","Datei loeschen und python3 install.py")
    ws=glob.glob("web/esm/**/*.wasm",recursive=True)
    add(bool(ws) and all(os.path.getsize(w)>100000 for w in ws) and os.path.isfile("web/esm/index.js"),"wllama-Dateien","%d wasm"%len(ws),"wllama neu bereitstellen (melden)")
    for host in ("huggingface.co","raw.githubusercontent.com","duckduckgo.com"):
        try:socket.create_connection((host,443),4).close();add(True,"Internet: "+host)
        except Exception:add(False,"Internet: "+host,"nicht erreichbar","WLAN/Mobilfunk pruefen",warn=True)
    sys.path.insert(0,os.getcwd())
    run=alive(CHAT) and alive(GWP)
    add(run or pre,"Server laeuft (Port %d und %d)"%(CHAT,GWP),"" if run else ("startet gleich" if pre else "nicht erreichbar"),"" if pre else "python3 bumblebee_start.py",warn=pre)
    try:
        import bumblebee_lab as L,bumblebee_web as G
        G.protect(L)
        if run:checks(CHAT,GWP,"Live")
        else:
            G.allow_port(31599);G.allow_port(31598);s=L.serve(31599);g=G.serve(31598)
            threading.Thread(target=s.serve_forever,daemon=True).start();threading.Thread(target=g.serve_forever,daemon=True).start();time.sleep(.4)
            checks(31599,31598,"Test");s.shutdown();g.shutdown()
    except Exception as e:add(False,"Server-Code ladbar",str(e)[:80],"python3 install.py")
    bad=[r for r in R if not r[0] and not r[1]]
    print()
    if not bad:print("ERGEBNIS: ALLES IN ORDNUNG. Wenn die Seite trotzdem 'server ○' zeigt: a-Shell muss vorne sein, iOS pausiert sie im Hintergrund.")
    else:
        print("ERGEBNIS: %d Problem(e). Loesungen:"%len(bad))
        for f in sorted({r[3] for r in bad if r[3]}):print("  ->",f)
    print("\nWichtig: Sobald du a-Shell verlaesst, wird der Server pausiert. Chat und Modell laufen danach im Safari weiter. Dateien, Web und Memo-Speichern brauchen a-Shell im Vordergrund; Aenderungen werden gepuffert und spaeter synchronisiert.")
if __name__=="__main__":main()
