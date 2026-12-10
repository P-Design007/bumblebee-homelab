import os,sys,time,json,shutil
HERE=os.getcwd();LAB=os.path.join(HERE,"HomeLab");CFG=os.path.join(HERE,".bb_sync")
S,E="<!-- desktop-start -->","<!-- desktop-end -->"
def say(*a):print(*a,flush=True)
def target():
    if len(sys.argv)>1:return os.path.abspath(os.path.expanduser(sys.argv[1]))
    try:return open(CFG).read().strip()
    except OSError:return ""
def writable(d):
    try:
        p=os.path.join(d,".bb_test");open(p,"w").write("x");os.remove(p);return True
    except OSError:return False
def read_dl(d,name):
    p=os.path.join(d,name)
    if os.path.isfile(p):return open(p,encoding="utf-8",errors="ignore").read()
    if os.path.isfile(os.path.join(d,"."+name+".icloud")):
        say("HINWEIS:",name,"liegt noch in iCloud. Dateien-App oeffnen, Datei antippen (laedt), dann erneut syncen.")
    return None
def main():
    T=target()
    if not T or not os.path.isdir(T):
        say("Sync-Ordner fehlt. Einmalig: pickFolder (iCloud Drive/HermesSync waehlen), dann:\n  python3 bumblebee_sync.py ~HermesSync");return 1
    if not writable(T):say("Keine Schreibrechte in",T,"- pickFolder erneut ausfuehren.");return 1
    open(CFG,"w").write(T);say("Sync-Ordner:",T)
    up=os.path.join(T,"to-desktop");down=os.path.join(T,"from-desktop")
    os.makedirs(up,exist_ok=True);os.makedirs(down,exist_ok=True)
    new=same=0;rows=[]
    for dp,dn,fn in os.walk(LAB):
        dn[:]=[d for d in dn if d not in("outbox","_diag","audio")]
        for f in sorted(fn):
            if not f.lower().endswith((".md",".txt")):continue
            s=os.path.join(dp,f);rel=os.path.relpath(s,LAB);d=os.path.join(up,rel)
            os.makedirs(os.path.dirname(d),exist_ok=True)
            if os.path.isfile(d) and os.path.getsize(d)==os.path.getsize(s) and os.path.getmtime(d)>=os.path.getmtime(s)-2:same+=1
            else:shutil.copy2(s,d);new+=1
            rows.append("- %s (%d Bytes, %s)"%(rel,os.path.getsize(s),time.strftime("%d.%m. %H:%M",time.localtime(os.path.getmtime(s)))))
    open(os.path.join(up,"INDEX.md"),"w",encoding="utf-8").write("# Von Bumblebee (iPhone), Stand %s\n\n%s\n"%(time.strftime("%d.%m.%Y %H:%M"),"\n".join(rows) or "(keine Dateien)"))
    say("iPhone -> Desktop:",new,"neu/geaendert,",same,"unveraendert")
    mem=read_dl(down,"MEMORY.md");usr=read_dl(down,"USER.md")
    txt=" ".join(" ".join(x.split()) for x in (usr,mem) if x)
    mp=os.path.join(LAB,"MEMORY.md");cur=open(mp,encoding="utf-8").read() if os.path.isfile(mp) else ""
    if S in cur and E in cur:cur=cur[:cur.index(S)]+cur[cur.index(E)+len(E):]
    cur=cur.rstrip("\n")+"\n"
    if txt:
        cur+=S+"\n- Desktop-Hermes: "+txt[:380]+"\n"+E+"\n";say("Desktop -> iPhone: Gedaechtnis uebernommen (%d Zeichen)"%min(len(txt),380))
    else:say("Desktop -> iPhone: noch keine MEMORY.md/USER.md in from-desktop")
    os.makedirs(LAB,exist_ok=True);open(mp,"w",encoding="utf-8").write(cur)
    open(os.path.join(T,"PROMPT.md"),"w",encoding="utf-8").write(PROMPT)
    open(os.path.join(T,"README.md"),"w",encoding="utf-8").write("HermesSync: to-desktop = vom iPhone (Bumblebee), from-desktop = vom Desktop-Hermes. PROMPT.md enthaelt den Text fuer Hermes am Desktop.\n")
    say("Fertig. Auf dem Desktop PROMPT.md an Hermes geben.");return 0
PROMPT="""Synchronisiere mit meinem iPhone (Bumblebee).
Sync-Ordner: iCloud Drive/HermesSync (Mac: ~/Library/Mobile Documents/com~apple~CloudDocs/HermesSync, Windows: iCloudDrive\\HermesSync im Benutzerordner).
1. Lies to-desktop/INDEX.md und alle dort genannten Dateien.
2. Uebernimm nur dauerhaft wichtige Fakten mit dem memory-Tool (Limits beachten), Details als Notiz oder Skill.
3. Kopiere danach deine memories/MEMORY.md und memories/USER.md nach from-desktop/ (ueberschreiben).
4. Melde kurz, was uebernommen wurde.
"""
if __name__=="__main__":sys.exit(main())
