"""Palette Ctrl+P : s'ouvre, filtre sans tenir compte des accents, lance l'action choisie, se ferme avec Échap."""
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
    visible = lambda: pg.evaluate("()=>!document.getElementById('palette').hidden")
    pg.keyboard.press("Control+p"); pg.wait_for_timeout(250)
    check("Ctrl+P ouvre la palette", visible())
    pg.keyboard.type("effacer cons"); pg.wait_for_timeout(250)
    check("le filtre trouve « Effacer console »", pg.evaluate("()=>[...document.querySelectorAll('#palette li .lb')].some(x=>/Effacer console/.test(x.textContent))"))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(150)
    check("Échap ferme la palette", not visible())
    pg.fill("#cmd", "x = 5"); pg.press("#cmd", "Enter"); pg.wait_for_timeout(500)
    pg.click("#bPalette"); pg.wait_for_timeout(200); pg.keyboard.type("effacer var"); pg.wait_for_timeout(200); pg.keyboard.press("Enter"); pg.wait_for_timeout(600)
    check("Entrée lance l'action choisie (variables effacées)", pg.evaluate("()=>document.querySelectorAll('#vars tbody tr:not(.empty-row)').length") == 0)
    check("la palette se ferme après le choix", not visible())
    pg.keyboard.press("Control+p"); pg.wait_for_timeout(200); pg.keyboard.type("zzzzqq"); pg.wait_for_timeout(200)
    check("message quand rien ne correspond", pg.evaluate("()=>!!document.querySelector('#palette li.empty')"))
    pg.keyboard.press("Escape")
    check("aucune erreur JavaScript", not errs)
    b.close()
sys.exit(1 if bad else 0)
