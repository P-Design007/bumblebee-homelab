import json
HOSTS=set();ORIGINS=set()
def allow_port(p):
    for h in ("127.0.0.1","localhost"):
        HOSTS.add("%s:%d"%(h,p));ORIGINS.add("http://%s:%d"%(h,p))
def ok(hd):
    if hd.get("Host","") not in HOSTS:return False
    o=hd.get("Origin")
    if o and o not in ORIGINS:return False
    return hd.get("Sec-Fetch-Site")!="cross-site"
def protect(L):
    allow_port(L.PORT)
    if getattr(L.H,"_bbg",False):return
    for n in ("do_GET","do_POST","do_HEAD"):
        if not hasattr(L.H,n):continue
        def mk(f):
            def w(self):
                if not ok(self.headers):
                    b=json.dumps({"error":"verboten"}).encode()
                    self.send_response(403);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.end_headers()
                    if self.command!="HEAD":self.wfile.write(b)
                    return
                return f(self)
            return w
        setattr(L.H,n,mk(getattr(L.H,n)))
    L.H._bbg=True
