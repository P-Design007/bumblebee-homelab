import os,sys,time,threading,socketserver
def ib(url):
    print("Eingebauter Browser:",url)
    try:os.system('internalbrowser "%s"'%url)
    except Exception as e:print("internalbrowser fehlgeschlagen:",e)
def run(L,G,D):
    socketserver.TCPServer.allow_reuse_address=True
    eh=L.H.end_headers
    def end(self):
        self.send_header("Cache-Control","no-store");eh(self)
    L.H.end_headers=end
    og=L.H.do_GET
    def doget(self):
        if self.path.split("?")[0]=="/live":self.path="/web/lab.html"
        return og(self)
    L.H.do_GET=doget
    threading.Thread(target=D.supervise,args=(L,G),daemon=True).start()
    for i in range(40):
        if D.alive(L.PORT) and D.alive(G.PORT):break
        time.sleep(.25)
    ok=D.alive(L.PORT)
    print("Server:","OK" if ok else "NICHT erreichbar - Befehl d fuer Diagnose")
    chat=lambda:"http://127.0.0.1:%d/?v=%d"%(L.PORT,int(time.time()))
    live=lambda:"http://127.0.0.1:%d/live?v=%d"%(L.PORT,int(time.time()))
    br=lambda:"http://127.0.0.1:%d/browser?v=%d"%(G.PORT,int(time.time()))
    print("Befehle: o = Chat, l = Live-Chat, b = Web-Browser, s = Status, d = Diagnose, q = Ende")
    if ok:ib(chat())
    while True:
        try:c=input("bb> ").strip().lower()
        except EOFError:time.sleep(30);continue
        except KeyboardInterrupt:break
        if c=="o":ib(chat())
        elif c=="l":ib(live())
        elif c=="b":ib(br())
        elif c=="s":print("Chat-Server",D.alive(L.PORT),"| Gateway",D.alive(G.PORT))
        elif c=="d":D.main()
        elif c in("q","exit"):break
        elif c:print("o, l, b, s, d oder q")
    print("Beendet.")
