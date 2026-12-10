import os,sys,time,threading
def ib(url):
    print("Eingebauter Browser:",url)
    try:os.system('internalbrowser "%s"'%url)
    except Exception as e:print("internalbrowser fehlgeschlagen:",e)
def run(L,G,D):
    eh=L.H.end_headers
    def end(self):
        self.send_header("Cache-Control","no-store");eh(self)
    L.H.end_headers=end
    threading.Thread(target=D.supervise,args=(L,G),daemon=True).start()
    for i in range(40):
        if D.alive(L.PORT) and D.alive(G.PORT):break
        time.sleep(.25)
    ok=D.alive(L.PORT)
    print("Server:","OK" if ok else "NICHT erreichbar - Befehl d fuer Diagnose")
    chat=lambda:"http://127.0.0.1:%d/?v=%d"%(L.PORT,int(time.time()))
    br=lambda:"http://127.0.0.1:%d/browser?v=%d"%(G.PORT,int(time.time()))
    print("Befehle: o = Chat oeffnen, b = Web-Browser, s = Status, d = Diagnose, q = Ende")
    if ok:ib(chat())
    while True:
        try:c=input("bb> ").strip().lower()
        except EOFError:time.sleep(30);continue
        except KeyboardInterrupt:break
        if c=="o":ib(chat())
        elif c=="b":ib(br())
        elif c=="s":print("Chat-Server",D.alive(L.PORT),"| Gateway",D.alive(G.PORT))
        elif c=="d":D.main()
        elif c in("q","exit"):break
        elif c:print("o, b, s, d oder q")
    print("Beendet.")
