import os,sys,json,re,time,mimetypes,urllib.parse,io,threading,traceback,contextlib,runpy,shutil,zipfile,base64,platform
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
ROOT=os.getcwd();LAB=os.path.join(ROOT,"HomeLab");LABR=os.path.realpath(LAB);RR=os.path.realpath(ROOT)
PORT=31416;MAXB=2000000;MAXBLOB=40000000;_lk=threading.Lock();T0=time.time();HITS=[0]
for d in ("","inbox","inbox/done","inbox/audio","sessions","outbox","projekte"):os.makedirs(os.path.join(LAB,d),exist_ok=True)
for n,t in [("MEMORY.md","# Bumblebee Gedaechtnis\n\n"),("README.md","# Bumblebee Home Lab\nsessions/ = Chatprotokolle, inbox/ = Sprachmemos, outbox/ = Exporte fuer Hermes.\n"),("projekte/hallo.py","print('Hallo aus dem Home Lab!')\n")]:
    if not os.path.exists(os.path.join(LAB,n)):open(os.path.join(LAB,n),"w",encoding="utf-8").write(t)
def safe(rel):
    rel=urllib.parse.unquote(rel or "").strip().lstrip("/")
    if not rel or "\x00" in rel:raise ValueError("leerer Pfad")
    p=os.path.realpath(os.path.join(LAB,rel))
    if not p.startswith(LABR+os.sep):raise ValueError("Pfad ausserhalb HomeLab")
    return p
def walk():
    for d,ds,fs in os.walk(LAB):
        ds[:]=[x for x in ds if not x.startswith(".")]
        for f in fs:
            if not f.startswith("."):yield os.path.join(d,f)
def rel(p):return os.path.relpath(p,LAB).replace(os.sep,"/")
def tree():
    o=[]
    for p in walk():
        try:o.append({"path":rel(p),"size":os.path.getsize(p),"mtime":int(os.path.getmtime(p))})
        except OSError:pass
    return sorted(o,key=lambda x:x["path"])
def disk():
    t=tree();s=shutil.disk_usage(ROOT);return {"lab_bytes":sum(x["size"] for x in t),"lab_files":len(t),"free_bytes":s.free}
def search(q):
    q=q.lower();o=[]
    for p in walk():
        if os.path.getsize(p)>500000 or p.endswith((".zip",".gguf",".m4a",".webm",".mp4",".wav")):continue
        try:
            for i,l in enumerate(open(p,encoding="utf-8",errors="ignore"),1):
                if q in l.lower():
                    o.append({"path":rel(p),"line":i,"text":l.strip()[:160]})
                    if len(o)>=30:return o
        except OSError:pass
    return o
def inbox():
    o=[];d=os.path.join(LAB,"inbox")
    for f in sorted(os.listdir(d)):
        p=os.path.join(d,f)
        if os.path.isfile(p) and not f.startswith(".") and f.lower().endswith((".txt",".md")):
            o.append({"name":f,"content":open(p,encoding="utf-8",errors="replace").read()[:3000]})
    return o
def export():
    n="outbox/bumblebee_export_"+time.strftime("%Y%m%d_%H%M%S")+".zip";z=safe(n)
    with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as zf:
        for p in walk():
            if not rel(p).startswith("outbox/"):zf.write(p,rel(p))
    return {"path":n,"size":os.path.getsize(z)}
def diag():
    g=lambda n:os.path.exists(os.path.join(ROOT,n))
    return {"version":5,"python":platform.python_version(),"cwd":ROOT,"uptime_s":int(time.time()-T0),"requests":HITS[0],"files":{n:g(n) for n in("bumblebee_lab.py","web/lab.html","web/sw.js","web/bg.jpg","web/marked.js","web/esm/index.js")},
      "models":[x for x in os.listdir(ROOT) if x.lower().endswith(".gguf")],"free_gb":round(shutil.disk_usage(ROOT).free/2**30,1)}
def run(path,timeout=20):
    f=safe(path)
    if not f.endswith(".py") or not os.path.isfile(f):raise ValueError("nur vorhandene .py-Dateien")
    src=open(f,encoding="utf-8",errors="replace").read()
    try:compile(src,f,"exec")
    except SyntaxError as e:return {"status":"syntaxfehler","output":"Zeile %s: %s"%(e.lineno,e.msg)}
    if not _lk.acquire(False):return {"output":"Es laeuft schon ein Skript.","status":"busy"}
    buf=io.StringIO();res={"status":"ok"};old=os.getcwd()
    def job():
        try:
            os.chdir(LAB)
            with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
                sys.argv=[f];runpy.run_path(f,run_name="__main__")
        except SystemExit:pass
        except BaseException:buf.write(traceback.format_exc());res["status"]="fehler"
        finally:
            try:os.chdir(old)
            except OSError:pass
            _lk.release()
    t=threading.Thread(target=job,daemon=True);t.start();t.join(timeout)
    if t.is_alive():res["status"]="zeitlimit";buf.write("\n[Zeitlimit %ds: Skript laeuft im Hintergrund weiter]"%timeout)
    res["output"]=buf.getvalue()[-20000:];return res
class H(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1";timeout=120
    def log_message(self,*a):pass
    def handle(self):
        try:super().handle()
        except (ConnectionError,TimeoutError):pass
    def heads(self,code,ct,n,more=None):
        self.send_response(code);self.send_header("Content-Type",ct);self.send_header("Content-Length",str(n))
        for k,v in {"Cross-Origin-Opener-Policy":"same-origin","Cross-Origin-Embedder-Policy":"require-corp","Cross-Origin-Resource-Policy":"same-origin","Accept-Ranges":"bytes","Cache-Control":"no-cache"}.items():self.send_header(k,v)
        for k,v in (more or {}).items():self.send_header(k,v)
        self.end_headers()
    def js(self,o,code=200):
        b=json.dumps(o).encode();self.heads(code,"application/json; charset=utf-8",len(b));self.wfile.write(b)
    def do_GET(self):
        HITS[0]+=1;u=urllib.parse.urlparse(self.path);q=urllib.parse.parse_qs(u.query);p=u.path
        try:
            if p=="/api/ping":return self.js({"ok":True,"v":5})
            if p=="/api/diag":return self.js(diag())
            if p=="/api/tree":return self.js(tree())
            if p=="/api/disk":return self.js(disk())
            if p=="/api/inbox":return self.js(inbox())
            if p=="/api/search":return self.js(search(q.get("q",[""])[0]) if q.get("q",[""])[0] else [])
            if p=="/api/file":
                f=safe(q.get("path",[""])[0])
                if not os.path.isfile(f):return self.js({"error":"nicht gefunden"},404)
                return self.sendfile(f)
            if p=="/api/read":
                f=safe(q.get("path",[""])[0])
                if not os.path.isfile(f):return self.js({"error":"nicht gefunden"},404)
                return self.js({"path":q["path"][0],"content":open(f,encoding="utf-8",errors="replace").read()[:MAXB]})
            if p=="/api/models":return self.js(sorted([{"name":x,"mb":os.path.getsize(os.path.join(ROOT,x))>>20} for x in os.listdir(ROOT) if x.lower().endswith(".gguf")],key=lambda m:m["name"]))
            if p=="/api/esm":
                o=[]
                for d,ds,fs in os.walk(os.path.join(ROOT,"web","esm")):
                    for f in fs:
                        if f.endswith(".wasm") or f in("index.js","index.min.js"):o.append("/"+os.path.relpath(os.path.join(d,f),ROOT).replace(os.sep,"/"))
                return self.js(sorted(o))
            return self.static(p)
        except ValueError as e:return self.js({"error":str(e)},400)
        except (ConnectionError,TimeoutError):pass
        except Exception as e:
            print("Serverfehler GET",p,e)
            try:self.js({"error":str(e)},500)
            except Exception:pass
    do_HEAD=do_GET
    def do_POST(self):
        p=urllib.parse.urlparse(self.path).path
        try:
            n=int(self.headers.get("Content-Length",0))
            if n>(MAXBLOB*2 if p in("/api/blob","/api/bg") else MAXB*2):return self.js({"error":"zu gross"},413)
            d=json.loads(self.rfile.read(n) or b"{}")
            if p=="/api/log":
                m=str(d.get("msg",""))[:600];print("[Seite] "+m)
                open(os.path.join(LAB,".debug.log"),"a",encoding="utf-8").write(time.strftime("%H:%M:%S ")+m+"\n");return self.js({"ok":True})
            if p=="/api/bg":
                b=base64.b64decode(d.get("b64",""))
                if len(b)>MAXBLOB or len(b)<100:return self.js({"error":"Bild ungueltig"},400)
                os.makedirs(os.path.join(ROOT,"web"),exist_ok=True);open(os.path.join(ROOT,"web","bg.jpg"),"wb").write(b);return self.js({"ok":True,"bytes":len(b)})
            if p=="/api/blob":
                b=base64.b64decode(d.get("b64",""))
                if len(b)>MAXBLOB:return self.js({"error":"Datei > 40 MB"},413)
                f=safe(d.get("path"));os.makedirs(os.path.dirname(f),exist_ok=True)
                open(f+".tmp","wb").write(b);os.replace(f+".tmp",f);return self.js({"ok":True,"bytes":len(b)})
            if p in("/api/write","/api/append"):
                c=d.get("content","");f=safe(d.get("path"))
                if len(c.encode())>MAXB:return self.js({"error":"Datei > 2 MB"},413)
                os.makedirs(os.path.dirname(f),exist_ok=True)
                if p=="/api/append":open(f,"a",encoding="utf-8").write(c)
                else:
                    open(f+".tmp","w",encoding="utf-8").write(c);os.replace(f+".tmp",f)
                return self.js({"ok":True,"bytes":len(c.encode())})
            if p=="/api/delete":
                f=safe(d.get("path"))
                if not os.path.isfile(f):return self.js({"error":"nicht gefunden"},404)
                tr=os.path.join(LAB,".papierkorb");os.makedirs(tr,exist_ok=True)
                os.replace(f,os.path.join(tr,str(int(time.time()))+"_"+os.path.basename(f)));return self.js({"ok":True})
            if p=="/api/inbox/done":
                f=safe("inbox/"+os.path.basename(d.get("name","")))
                if os.path.isfile(f):os.replace(f,safe("inbox/done/"+str(int(time.time()))+"_"+os.path.basename(f)))
                return self.js({"ok":True})
            if p=="/api/export":return self.js(export())
            if p=="/api/run":return self.js(run(d.get("path"),min(int(d.get("timeout",20)),60)))
            return self.js({"error":"unbekannt"},404)
        except ValueError as e:return self.js({"error":str(e)},400)
        except (ConnectionError,TimeoutError):pass
        except Exception as e:
            print("Serverfehler POST",p,e)
            try:self.js({"error":str(e)},500)
            except Exception:pass
    def static(self,p):
        p=urllib.parse.unquote(p)
        if p=="/":p="/web/lab.html"
        if p=="/sw.js":p="/web/sw.js"
        f=os.path.realpath(ROOT+p)
        if not f.startswith(RR+os.sep) or not os.path.isfile(f) or f.endswith((".py",".bak")) or "/HomeLab/" in f:return self.js({"error":"404"},404)
        return self.sendfile(f,{"Service-Worker-Allowed":"/"} if f.endswith("sw.js") else None)
    def sendfile(self,f,more=None):
        more=dict(more or {});sz=os.path.getsize(f);a,b=0,sz-1;code=200
        m=re.match(r"bytes=(\d*)-(\d*)",self.headers.get("Range",""))
        if m and (m.group(1) or m.group(2)):
            if m.group(1):a=int(m.group(1));b=int(m.group(2)) if m.group(2) else sz-1
            else:a=max(0,sz-int(m.group(2)))
            b=min(b,sz-1);code=206;more["Content-Range"]="bytes %d-%d/%d"%(a,b,sz)
        ct=mimetypes.guess_type(f)[0] or "application/octet-stream"
        if f.endswith(".js"):ct="text/javascript"
        if f.endswith(".wasm"):ct="application/wasm"
        if f.endswith(".html"):ct="text/html; charset=utf-8"
        if f.endswith(".m4a"):ct="audio/mp4"
        self.heads(code,ct,b-a+1,more)
        if self.command=="HEAD":return
        with open(f,"rb") as fh:
            fh.seek(a);left=b-a+1
            while left>0:
                c=fh.read(min(1<<20,left))
                if not c:break
                self.wfile.write(c);left-=len(c)
class S(ThreadingHTTPServer):
    daemon_threads=True
    def handle_error(self,request,client_address):
        e=sys.exc_info()[1]
        if not isinstance(e,(ConnectionError,TimeoutError)):print("Verbindungsfehler:",repr(e))
def serve(port=PORT):return S(("127.0.0.1",port),H)
if __name__=="__main__":
    print("BUMBLEBEE HOME LAB v5: http://127.0.0.1:%d"%PORT);serve().serve_forever()
