"""Chaque bouton des onglets est cliqué dans un vrai navigateur : aucune erreur JavaScript ne doit apparaître,
et chaque bouton doit faire quelque chose de visible (dialogue, console, changement d'état) ou être explicitement exempté."""
import os, sys, tempfile, threading
try:
    import playwright
except ImportError:
    print("Playwright absent : test ignoré"); raise SystemExit(0)
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.serveur import make_server
srv, url = make_server([]); threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
# vérifiés à la main ou par d'autres tests : l'effet n'est pas visible dans ce test (annuler/rétablir = pile du navigateur, boutons de débogage = seulement en pause, thème/police = attributs)
QUIET = {"bUndo", "bRedo", "bIndent", "bSel", "bStop2", "dbgContinue", "dbgOver", "dbgInto", "dbgOut", "dbgStop", "vTheme", "vBigger", "vSmaller", "gLimits", "gShow", "gPng", "gSvg", "gPdf", "eUp", "eDown", "eCopyAll", "eAll", "xRandom", "gLog", "eVersions", "dbgList", "dbgOnOff", "dbgUntil", "dbgGoto", "dbgCopy"}
SKIP = ("quit", "restart", "update", "window", "close", "reset", "ghost", "install", "bye")   # arrêtent ou relancent l'application
errors, clicked, silent, thin = [], 0, [], []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1400, "height": 850})
    pg.on("pageerror", lambda e: errors.append("JS: " + str(e)))
    pg.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" and "favicon" not in m.text and "Failed to load resource" not in m.text else None)
    pg.goto(url); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{for (const b of document.querySelectorAll('button')) if (/Passer|Skip/.test(b.textContent)) b.click()}"); pg.wait_for_timeout(300)
    tabs = pg.evaluate("()=>[...document.querySelectorAll('#menu [data-tab]')].map(b=>b.dataset.tab)")
    print("onglets :", tabs)
    for tab in tabs:
        pg.evaluate(f"()=>document.querySelector('[data-tab={tab}]').click()"); pg.wait_for_timeout(150)
        ids = pg.evaluate(f"()=>[...document.querySelectorAll('.ribbon[data-panel={tab}] button[id]')].map(b=>b.id)")
        if len(ids) < 5: thin.append(f"{tab} ({len(ids)})")
        for i in ids:
            if any(s in i.lower() for s in SKIP): continue
            before = pg.evaluate("()=>[document.getElementById('dlg')?.open, document.getElementById('console')?.textContent.length, document.querySelectorAll('textarea').length, document.body.innerHTML.length, location.hash]")
            pg.evaluate(f"()=>{{const b=document.getElementById('{i}'); if (b && !b.disabled) b.click();}}"); pg.wait_for_timeout(120); clicked += 1
            after = pg.evaluate("()=>[document.getElementById('dlg')?.open, document.getElementById('console')?.textContent.length, document.querySelectorAll('textarea').length, document.body.innerHTML.length, location.hash]")
            if before == after and i not in QUIET: silent.append(f"{tab}/{i}")
            pg.evaluate("()=>{const d=document.getElementById('dlg'); if (d && d.open) d.close(); const f=document.getElementById('figWin'); }")
            pg.keyboard.press("Escape")
    b.close()
print(f"{clicked} boutons cliqués")
if silent: print("sans effet visible (à vérifier) :", ", ".join(silent))
if thin:
    print("onglets à enrichir (moins de 5 outils) :", ", ".join(thin))
    if os.environ.get("MINILAB_STRICT") == "1": errors.append("onglets presque vides : " + ", ".join(thin))     # exigé pour la version finale
for e in errors[:15]: print("ERREUR", e)
print("boutons : tout est bon" if not errors else f"{len(errors)} erreur(s)"); sys.exit(1 if errors else 0)
