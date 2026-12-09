"""Édition et Exécution : opérations sur les lignes, nettoyage, exécution jusqu'ici, chronomètre (vrai navigateur)."""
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
    pg.goto(url); pg.wait_for_timeout(2500); ev = pg.evaluate
    def setsrc(text, pos=0):
        ev("([t,p])=>{src.value=t; src.focus(); src.setSelectionRange(p,p); src.dispatchEvent(new Event('input'))}", [text, pos])
    def val(): return ev("()=>src.value")
    def click(i): ev(f"()=>document.getElementById('{i}').click()"); pg.wait_for_timeout(300)
    setsrc("a=1;\nb=2;\nc=3;", 0); click("eDup"); check("dupliquer la ligne", val() == "a=1;\na=1;\nb=2;\nc=3;")
    setsrc("a=1;\nb=2;\nc=3;", 5); click("eDel"); check("supprimer la ligne", val() == "a=1;\nc=3;")
    setsrc("a=1;\nb=2;\nc=3;", 5); click("eUp"); check("monter la ligne", val() == "b=2;\na=1;\nc=3;")
    setsrc("a=1;\nb=2;\nc=3;", 5); click("eDown"); check("descendre la ligne", val() == "a=1;\nc=3;\nb=2;")
    setsrc("a=1;\nb=2;\nc=3;", 12); click("eDel"); check("supprimer la dernière ligne", val() == "a=1;\nb=2;")
    setsrc("a=1;   \n\n\n\nb=2;\t", 0); click("eTrim"); check("nettoyer le fichier", val() == "a=1;\n\nb=2;")
    setsrc("x=1;\ny=2;\nz=3;", 7); click("xUntil"); pg.wait_for_timeout(1500)
    names = ev("()=>variables.map(v=>v.name)")
    check("jusqu'ici : x et y définies, pas z", "x" in names and "y" in names and "z" not in names)
    click("xClearVars"); pg.wait_for_timeout(500); ev("()=>{const b=[...document.querySelectorAll('#dlg button')].find(x=>x.textContent.includes('OK')||x.classList.contains('primary')); if(b) b.click();}"); pg.wait_for_timeout(1200)
    check("effacer les variables (avec confirmation)", not ev("()=>variables.length"))
    check("aucune erreur JavaScript", not errs)
print(f"{len(bad)} échec(s)" if bad else "édition : tout est bon"); sys.exit(1 if bad else 0)
