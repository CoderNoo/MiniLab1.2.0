"""Audit 1.3.2 : script sans titre exécuté sans « Enregistrer sous », noms de fichier valides, bandeau d'erreur court, Exécuter à sa place."""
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
    pg.click("#src"); pg.keyboard.type("x = 6*7"); pg.click("#bRun"); pg.wait_for_timeout(1200)
    check("exécuter un script sans titre n'ouvre pas « Enregistrer sous »", not pg.evaluate("()=>document.getElementById('dlg').open"))
    check("le résultat s'affiche dans la console", "42" in pg.inner_text("#out"))
    ok = lambda n: pg.evaluate("n=>badFileName(n)===''", n)
    check("calcul_aire.m est accepté", ok("calcul_aire.m")); check("donnees.csv est accepté", ok("données 2024.csv"))
    check("un nom .m avec espace est refusé", not ok("mon script.m")); check("un nom .m avec accent est refusé", not ok("é.m"))
    check("un nom .m qui commence par un chiffre est refusé", not ok("1abc.m")); check("un nom avec : est refusé", not ok("a:b.m"))
    check("un nom réservé de Windows est refusé", not ok("con.m")); check("un nom qui finit par un point est refusé", not ok("abc."))
    pg.click("#src"); pg.keyboard.press("Control+a"); pg.keyboard.type("A = [1 2; 2 4];\nB = inv(A)"); pg.click("#bRun"); pg.wait_for_timeout(1500)
    check("le bandeau d'erreur ne répète pas le conseil", pg.evaluate("()=>{const s=document.querySelector('#problems small'); return !s || s.textContent.trim()===''}"))
    pg.click("#src"); pg.keyboard.press("Control+a"); pg.keyboard.type("y = 1 +\n"); pg.click("#bRun"); pg.wait_for_timeout(1800)
    check("une même erreur n'apparaît qu'une fois dans le bandeau", pg.inner_text("#problems").count("Ligne 1") == 1)
    for w in (1280, 1000, 800):
        pg.set_viewport_size({"width": w, "height": 700}); pg.wait_for_timeout(250)
        same = pg.evaluate("()=>{const r=document.getElementById('bRun').getBoundingClientRect(), m=document.querySelector('#menu button').getBoundingClientRect(); return Math.abs((r.top+r.height/2)-(m.top+m.height/2))<30}")
        check(f"Exécuter reste sur la ligne des onglets à {w} px", same)
        check(f"aucun débordement horizontal à {w} px", pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth"))
    check("aucune erreur JavaScript", not errs)
    b.close()
sys.exit(1 if bad else 0)
