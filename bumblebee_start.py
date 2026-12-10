import os,sys,glob
sys.path.insert(0,os.getcwd())
print("=== BUMBLEBEE v5 START ===")
need=[("web/lab.html",os.path.exists("web/lab.html")),("wllama (web/esm)",bool(glob.glob("web/esm/**/*.wasm",recursive=True)) and bool(glob.glob("web/esm/index*.js")))]
for n,o in need:print(("OK     " if o else "FEHLT  ")+n)
if not all(o for n,o in need):print("Installer erneut ausfuehren.");sys.exit(1)
import bumblebee_lab as L
try:s=L.serve(L.PORT)
except OSError:
    print("Port %d belegt: Server laeuft schon. Safari: http://127.0.0.1:%d"%(L.PORT,L.PORT));sys.exit(0)
print("LAUFT: http://127.0.0.1:%d   (NEUE Adresse, Port %d)\nDie Seite zeigt oben die Version v5. Fehler der Seite erscheinen hier als [Seite] ...\nStopp: Strg+C. Fenster offen lassen, bis die Seite 'Modell bereit' meldet."%(L.PORT,L.PORT))
try:s.serve_forever()
except KeyboardInterrupt:print("Beendet.")
