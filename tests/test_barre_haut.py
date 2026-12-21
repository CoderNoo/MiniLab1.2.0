"""Barre du haut : Exécuter et Arrêter restent visibles à toute largeur, même avec le mode fantôme, la mise à jour et la cloche."""
import os, sys, tempfile, threading
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
open(os.environ["MINILAB_DATA"] + "/reglages.json", "w").write('{"schema":3,"langue":"fr","accueil":false,"visite":true,"theme":"clair"}')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.serveur import make_server
srv, url = make_server([]); threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
bad = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 800}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(2200); pg.evaluate("()=>{const d=document.getElementById('dlg'); if(d.open) d.close();}")
    for lang in ("fr", "en"):
        pg.evaluate("l=>{I18N.set(l); dispatchEvent(new Event('langue'))}", lang)
        pg.evaluate("()=>{for(const i of ['bGhost','bUpdate']) document.getElementById(i).hidden=false; const c=document.getElementById('bellCount'); c.hidden=false; c.textContent='12'}")
        for w in (760, 800, 900, 1000, 1150, 1280, 1366, 1500, 1920):
            pg.set_viewport_size({"width": w, "height": 700}); pg.wait_for_timeout(150)
            r = pg.evaluate("""()=>{const q=i=>document.getElementById(i).getBoundingClientRect(), a=q('bRun'), s=q('bStop');
                return {run:a.right, stop:s.right, left:a.left, w:innerWidth, over:document.documentElement.scrollWidth>innerWidth,
                        row:Math.abs((a.top+a.height/2)-(s.top+s.height/2))<4, one:a.height<50}}""")
            ok = r["stop"] <= r["w"] and r["left"] >= 0 and not r["over"] and r["row"] and r["one"]
            print(("OK    " if ok else "ECHEC ") + f"[{lang}] {w} px : Exécuter/Arrêter visibles avec fantôme + mise à jour + cloche")
            if not ok: bad.append((lang, w, r))
    pg.screenshot(path="/tmp/cp/barre760.png", clip={"x": 0, "y": 0, "width": 760, "height": 60}) if False else None
    print(("OK    " if not errs else "ECHEC ") + "aucune erreur JavaScript")
    if errs: bad.append(errs)
    b.close()
print(bad or "barre du haut : tout est bon")
sys.exit(1 if bad else 0)
