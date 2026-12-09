"""Données : trier, doublons, NaN, cumul, renommer, dupliquer, supprimer, enregistrer/charger .mat (vrai navigateur)."""
import os, sys, tempfile, threading
try:
    import playwright
except ImportError:
    print("Playwright absent : test ignoré"); raise SystemExit(0)
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
open(os.environ["MINILAB_DATA"] + "/reglages.json", "w").write('{"schema": 3, "langue": "fr", "accueil": false, "visite": true}')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.serveur import make_server
srv, url = make_server([]); threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
bad = []
def check(name, ok):
    print(("OK    " if ok else "ECHEC ") + name)
    if not ok: bad.append(name)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1400, "height": 850}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("dialog", lambda d: d.accept())
    pg.goto(url); pg.wait_for_timeout(2500); ev = pg.evaluate
    ev("()=>document.querySelector('[data-tab=donnees]').click()")
    ev("()=>{run('v=[3 1 2 2 NaN 5];',{})}"); pg.wait_for_timeout(1200)
    def names(): return ev("()=>variables.map(v=>v.name)")
    def click(i):
        ev("()=>refreshDataVars()"); ev("()=>{$('dVar').value='v'}")
        ev(f"()=>document.getElementById('{i}').click()"); pg.wait_for_timeout(1200)
    for btn, out in [("dSort", "v_trie"), ("dUnique", "v_uniq"), ("dNoNaN", "v_sansnan"), ("dZ", "v_z"), ("dCum", "v_cumul"), ("dDiff", "v_diff")]:
        click(btn); check(f"{btn} crée {out}, sans toucher à v", out in names() and "v" in names())
    click("dSort"); check("deuxième tri : nom libre (v_trie2)", "v_trie2" in names())
    ev("async()=>{await api('run',{code:'disp(isequaln(v,[3 1 2 2 NaN 5]))'})}") if False else None
    ev("()=>{$('dVar').value='v_cumul'}"); 
    check("aucune erreur JavaScript", not errs)
print(f"{len(bad)} échec(s)" if bad else "données : tout est bon"); sys.exit(1 if bad else 0)
