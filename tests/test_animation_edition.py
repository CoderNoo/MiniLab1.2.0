"""Taper dans l'éditeur ne doit déclencher aucune animation (onglets, barre d'onglets, fenêtre)."""
import os, sys, tempfile, threading
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
open(os.environ["MINILAB_DATA"] + "/reglages.json", "w").write('{"schema":3,"langue":"fr","accueil":false,"visite":true,"theme":"clair"}')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.serveur import make_server
srv, url = make_server([]); threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
bad = []
def check(n, ok):
    print(("OK    " if ok else "ECHEC ") + n)
    if not ok: bad.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 800}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(2200); pg.evaluate("()=>{const d=document.getElementById('dlg'); if(d.open) d.close();}")
    pg.click("#src"); pg.wait_for_timeout(1500)
    pg.keyboard.type("x = 1;"); pg.wait_for_timeout(60)
    anim = pg.evaluate("()=>document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.closest&&a.effect.target.closest('#tabs,.tab,#top,.ribbon')&&a.animationName).map(a=>a.animationName)")
    check("aucune animation d'onglet ou de ruban pendant la frappe : %s" % anim, not anim)
    check("aucune erreur JavaScript", not errs)
    b.close()
sys.exit(1 if bad else 0)
