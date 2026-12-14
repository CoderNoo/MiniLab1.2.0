"""La CSP exige Trusted Types : aucune écriture HTML non autorisée ne doit se produire pendant une visite complète de l'interface."""
import os, sys, tempfile, threading
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
open(os.environ["MINILAB_DATA"] + "/reglages.json", "w").write('{"schema":3,"langue":"fr","accueil":true,"visite":true,"theme":"clair"}')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.serveur import make_server
srv, url = make_server([]); threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
bad = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 800})
    pg.on("pageerror", lambda e: bad.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and bad.append(m.text))
    pg.add_init_script("document.addEventListener('securitypolicyviolation', e => window.__v = (window.__v||[]).concat(e.violatedDirective + ' ' + e.sample))")
    pg.goto(url); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const w=document.getElementById('welcome'); if(w) w.remove(); const d=document.getElementById('dlg'); if(d&&d.open) d.close();}")
    for t in ("edition", "execution", "donnees", "exercices", "debogage", "graphiques", "affichage", "aide"):
        if pg.query_selector(f'#menu button[data-tab="{t}"]'): pg.click(f'#menu button[data-tab="{t}"]'); pg.wait_for_timeout(150)
    for i in ("bSettings", "bNews", "bAbout", "bDocs"):
        try: pg.click("#menu button[data-tab=\"aide\"]"); pg.click("#" + i, timeout=1500); pg.wait_for_timeout(500); pg.keyboard.press("Escape")
        except Exception: pass
    pg.fill("#cmd", "x = 3"); pg.press("#cmd", "Enter"); pg.wait_for_timeout(500)
    viol = pg.evaluate("window.__v || []"); b.close()
ok = not bad and not viol
print("Trusted Types :", "OK" if ok else f"ECHEC {bad[:3]} {viol[:3]}"); sys.exit(0 if ok else 1)
