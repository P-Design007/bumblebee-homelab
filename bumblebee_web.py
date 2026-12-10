import os,sys,re,json,time,socket,ipaddress,threading,html as H
import urllib.request,urllib.parse,urllib.error
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
ROOT=os.getcwd();LAB=os.path.join(ROOT,"HomeLab");PORT=31417;MAIN=31416;ALLOW_PRIVATE=False
UA="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
HOSTS=set();ORIGINS=set()
def allow_port(p):
    for h in ("127.0.0.1","localhost"):HOSTS.add("%s:%d"%(h,p));ORIGINS.add("http://%s:%d"%(h,p))
allow_port(PORT);allow_port(MAIN)
def origin_ok(hd,strict=True):
    if hd.get("Host","") not in HOSTS:return False
    if not strict:return True
    o=hd.get("Origin")
    if o and o not in ORIGINS:return False
    return hd.get("Sec-Fetch-Site")!="cross-site"
def protect(L):
    if getattr(L.H,"_bbp",False):return
    for n in ("do_GET","do_POST","do_HEAD"):
        if not hasattr(L.H,n):continue
        def mk(f):
            def w(self):
                if not origin_ok(self.headers):
                    b=b'{"error":"verboten"}';self.send_response(403);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b);return
                return f(self)
            return w
        setattr(L.H,n,mk(getattr(L.H,n)))
    L.H._bbp=True
def guard_url(u):
    p=urllib.parse.urlparse(u)
    if p.scheme not in("http","https") or not p.hostname:raise ValueError("nur http/https-Adressen")
    if not ALLOW_PRIVATE:
        for a in socket.getaddrinfo(p.hostname,p.port or (443 if p.scheme=="https" else 80),proto=socket.IPPROTO_TCP):
            ip=ipaddress.ip_address(a[4][0].split("%")[0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:raise ValueError("lokale Adressen sind gesperrt")
    return u
class RH(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,hdrs,newurl):
        guard_url(newurl);return super().redirect_request(req,fp,code,msg,hdrs,newurl)
OP=urllib.request.build_opener(RH)
def get(url,maxb=3000000):
    guard_url(url)
    r=OP.open(urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"text/html,application/xhtml+xml,*/*;q=0.8","Accept-Language":"de,en;q=0.8"}),timeout=20)
    d=r.read(maxb+1);return r.geturl(),getattr(r,"status",200),r.headers.get("Content-Type",""),d[:maxb]
def decode(d,ct):
    enc=None;m=re.search(r"charset=([\w-]+)",ct,re.I)
    if m:enc=m.group(1)
    else:
        m=re.search(rb"charset=[\"']?([\w-]+)",d[:3000],re.I)
        if m:enc=m.group(1).decode("ascii","ignore")
    for e in (enc,"utf-8"):
        try:return d.decode(e or "utf-8")
        except Exception:pass
    return d.decode("latin-1")
class R(HTMLParser):
    BL={"p","div","br","li","h1","h2","h3","h4","h5","h6","tr","section","article","header","footer","ul","ol","table","pre","blockquote"}
    SK={"script","style","noscript","svg","template"}
    def __init__(s,base):
        super().__init__(convert_charrefs=True);s.base=base;s.t=[];s.title="";s.links=[];s.skip=0;s.it=False;s.a=None
    def handle_starttag(s,tag,at):
        if tag=="title":s.it=True
        if tag in s.SK:s.skip+=1
        if tag in s.BL:s.t.append("\n")
        if tag=="li":s.t.append("• ")
        if tag=="a":
            h=dict(at).get("href")
            if h and not h.startswith(("javascript:","#","mailto:","tel:")):s.a=[urllib.parse.urljoin(s.base,h),[]]
    def handle_endtag(s,tag):
        if tag=="title":s.it=False
        if tag in s.SK and s.skip:s.skip-=1
        if tag in s.BL:s.t.append("\n")
        if tag=="a" and s.a:
            x=" ".join("".join(s.a[1]).split())
            if x and len(s.links)<80:
                s.links.append({"t":x[:90],"u":s.a[0]});s.t.append("[%d]"%len(s.links))
            s.a=None
    def handle_data(s,d):
        if s.it:s.title+=d;return
        if s.skip:return
        s.t.append(d)
        if s.a is not None:s.a[1].append(d)
def reader(h,base):
    p=R(base)
    try:p.feed(h)
    except Exception:pass
    t=re.sub(r"[ \t\r\f\v]+"," ","".join(p.t));t=re.sub(r" ?\n ?","\n",t);t=re.sub(r"\n{3,}","\n\n",t).strip()
    return " ".join(p.title.split())[:200],t,p.links
def parse_ddg(h):
    out=[];cur=None
    for m in re.finditer(r"<a\b([^>]*)>(.*?)</a>",h,re.S):
        at,inner=m.group(1),m.group(2)
        if "result__a" in at:
            hm=re.search(r'href="([^"]*)"',at)
            if not hm:continue
            href=H.unescape(hm.group(1));mm=re.search(r"uddg=([^&]+)",href)
            u=urllib.parse.unquote(mm.group(1)) if mm else ("https:"+href if href.startswith("//") else href)
            cur={"title":H.unescape(re.sub(r"<[^>]+>","",inner)).strip(),"url":u,"snippet":""};out.append(cur)
        elif "result__snippet" in at and cur is not None and not cur["snippet"]:
            cur["snippet"]=H.unescape(re.sub(r"<[^>]+>","",inner)).strip()
    return [x for x in out if x["url"].startswith("http")][:8]
def search(q):
    err=""
    try:
        f,st,ct,d=get("https://html.duckduckgo.com/html/?q="+urllib.parse.quote(q))
        r=parse_ddg(decode(d,ct))
        if r:return {"ok":True,"engine":"duckduckgo","results":r}
    except Exception as e:err=str(e)[:80]
    try:
        f,st,ct,d=get("https://de.wikipedia.org/w/api.php?action=opensearch&limit=8&format=json&search="+urllib.parse.quote(q))
        j=json.loads(decode(d,ct));r=[{"title":a,"url":c,"snippet":b} for a,b,c in zip(j[1],j[2],j[3])]
        return {"ok":True,"engine":"wikipedia","results":r,"note":err}
    except Exception as e:return {"ok":False,"error":"Suche fehlgeschlagen: "+(err or str(e)[:80])}
SCRIPT="""document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.href;if(!/^https?:/.test(h))return;e.preventDefault();parent.postMessage({bbgo:h},'*')},true);document.addEventListener('submit',function(e){var f=e.target;if((f.method||'get').toLowerCase()!=='get')return;e.preventDefault();var u=new URL(f.action||location.href);new FormData(f).forEach(function(v,k){u.searchParams.set(k,v)});parent.postMessage({bbgo:u.href},'*')},true);"""
class G(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1";timeout=60
    def log_message(s,*a):pass
    def cors(s):
        o=s.headers.get("Origin")
        return {"Access-Control-Allow-Origin":o,"Vary":"Origin","Cross-Origin-Resource-Policy":"cross-origin"} if o in ORIGINS else {"Cross-Origin-Resource-Policy":"same-origin"}
    def out(s,code,body,ct="application/json; charset=utf-8",more=None):
        if isinstance(body,(dict,list)):body=json.dumps(body,ensure_ascii=False)
        if isinstance(body,str):body=body.encode("utf-8")
        s.send_response(code);s.send_header("Content-Type",ct);s.send_header("Content-Length",str(len(body)));s.send_header("Cache-Control","no-store")
        h=dict(s.cors());h.update(more or {})
        for k,v in h.items():s.send_header(k,v)
        s.end_headers()
        if s.command!="HEAD":s.wfile.write(body)
    def do_OPTIONS(s):
        if not origin_ok(s.headers):return s.out(403,{"error":"verboten"})
        s.out(204,b"",more={"Access-Control-Allow-Methods":"GET,POST","Access-Control-Allow-Headers":"Content-Type"})
    def do_GET(s):
        u=urllib.parse.urlparse(s.path);q=urllib.parse.parse_qs(u.query);p=u.path
        try:
            if p=="/p":
                if not origin_ok(s.headers,False):return s.out(403,{"error":"verboten"})
                return s.proxy(q.get("u",[""])[0])
            if not origin_ok(s.headers):return s.out(403,{"error":"verboten"})
            if p=="/api/ping":return s.out(200,{"ok":True,"gateway":1})
            if p=="/browser":
                f=os.path.join(ROOT,"web","browser.html")
                return s.out(200,open(f,"rb").read(),"text/html; charset=utf-8") if os.path.isfile(f) else s.out(404,{"error":"browser.html fehlt"})
            if p=="/fetch":
                url=q.get("url",[""])[0];f,st,ct,d=get(url)
                if "html" in ct.lower() or not ct:
                    t,x,l=reader(decode(d,ct),f)
                else:t,x,l=f,"(Kein HTML: %s, %d Bytes)"%(ct,len(d)),[]
                return s.out(200,{"ok":True,"url":url,"final":f,"status":st,"title":t,"text":x[:20000],"links":l,"bytes":len(d)})
            if p=="/search":return s.out(200,search(q.get("q",[""])[0]))
            s.out(404,{"error":"unbekannt"})
        except ValueError as e:s.out(200,{"ok":False,"error":str(e)})
        except urllib.error.HTTPError as e:s.out(200,{"ok":False,"error":"HTTP %d von der Seite"%e.code})
        except (ConnectionError,TimeoutError):pass
        except Exception as e:s.out(200,{"ok":False,"error":"Abruf fehlgeschlagen: "+str(e)[:120]})
    def proxy(s,url):
        f,st,ct,d=get(url,15000000)
        h={"Content-Security-Policy":"sandbox allow-scripts allow-forms allow-popups allow-modals","Cross-Origin-Resource-Policy":"cross-origin"}
        if "html" in ct.lower() or d[:300].lstrip().lower().startswith((b"<!doctype html",b"<html")):
            t=decode(d,ct);t=re.sub(r"<meta[^>]+http-equiv=[\"']?content-security-policy[^>]*>","",t,flags=re.I)
            inj='<base href="%s"><script>%s</script>'%(H.escape(f,True),SCRIPT);m=re.search(r"<head[^>]*>",t,re.I)
            t=(t[:m.end()]+inj+t[m.end():]) if m else inj+t
            return s.out(200,t,"text/html; charset=utf-8",h)
        s.out(200,d,ct or "application/octet-stream",h)
    def do_POST(s):
        try:
            if not origin_ok(s.headers):return s.out(403,{"error":"verboten"})
            n=int(s.headers.get("Content-Length",0))
            if n>400000:return s.out(413,{"error":"zu gross"})
            d=json.loads(s.rfile.read(n) or b"{}")
            if urllib.parse.urlparse(s.path).path=="/save":
                os.makedirs(os.path.join(LAB,"inbox"),exist_ok=True);name="inbox/web-"+time.strftime("%Y%m%d-%H%M%S")+".md"
                open(os.path.join(LAB,name),"w",encoding="utf-8").write("# %s\n%s\n\n%s\n"%(str(d.get("title",""))[:200],str(d.get("url",""))[:500],str(d.get("text",""))[:300000]))
                return s.out(200,{"ok":True,"path":name})
            s.out(404,{"error":"unbekannt"})
        except Exception as e:s.out(400,{"ok":False,"error":str(e)[:100]})
class S(ThreadingHTTPServer):
    daemon_threads=True
    def handle_error(self,r,a):pass
def serve(port=PORT):
    allow_port(port);return S(("127.0.0.1",port),G)
if __name__=="__main__":
    print("BUMBLEBEE WEB-GATEWAY: http://127.0.0.1:%d/browser"%PORT);serve().serve_forever()
