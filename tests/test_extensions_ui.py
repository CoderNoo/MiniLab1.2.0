"""Extensions : le bouton d'installation après l'erreur, la fenêtre de confirmation et la page Paramètres > Extensions."""
import os, sys, tempfile, threading, json
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
open(os.environ["MINILAB_DATA"] + "/reglages.json", "w").write('{"schema":3,"langue":"fr","accueil":false,"visite":true,"theme":"clair"}')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.serveur import make_server
srv, url = make_server([]); threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
bad = []
def check(ok, text):
    print(("OK    " if ok else "ECHEC ") + text)
    if not ok: bad.append(text)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 800}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(2200); pg.evaluate("()=>{const d=document.getElementById('dlg'); if(d.open) d.close();}")
    # 1. une vraie erreur de la console propose l'installation
    pg.evaluate("()=>{document.getElementById('cmd').value='y = solve(1,2)'}")
    pg.evaluate("()=>runCommand ? 0 : 0") if False else None
    r = pg.evaluate("""async()=>{ const r = await api('run', {code: 'y = solve(1,2)'}); return r }""")
    pg.wait_for_timeout(1500)
    btn = pg.locator("#out button", has_text="Installer l'extension")
    check(btn.count() == 1, "l'erreur d'une fonction d'extension propose « Installer l'extension… (≈ 4 Mo) »")
    check("4 Mo" in (btn.first.inner_text() if btn.count() else ""), "le poids est annoncé sur le bouton")
    btn.first.click(); pg.wait_for_timeout(400)
    dlg = pg.locator("#dlg")
    check(dlg.is_visible() and "Calcul symbolique" in dlg.inner_text() and "Aucune permission" in dlg.inner_text(), "la confirmation explique le poids, la vérification et l'absence de permission")
    pg.screenshot(path="/tmp/cp/ext_confirm.png")
    dlg.get_by_role("button", name="Plus tard").click(); pg.wait_for_timeout(200)
    # 2. mode fantôme : message clair, aucun téléchargement
    pg.evaluate("()=>{settings.fantome=true}")
    pg.locator("#out button", has_text="Installer l'extension").first.click(); pg.wait_for_timeout(300)
    check("fantôme" in pg.locator("#dlg").inner_text().lower(), "en mode fantôme : message clair, pas de téléchargement")
    pg.locator("#dlg button").first.click(); pg.evaluate("()=>{settings.fantome=false}")
    # 3. page Paramètres > Extensions
    pg.evaluate("()=>openSettings('Extensions')"); pg.wait_for_timeout(700)
    txt = pg.locator("#dlg").inner_text()
    check("Calcul symbolique" in txt and "Non installée" in txt and "Journal de sécurité" in txt, "Paramètres > Extensions : carte, état et journal de sécurité")
    check(pg.locator("#dlg .ext-card button", has_text="Installer").count() == 1, "bouton Installer présent")
    pg.screenshot(path="/tmp/cp/ext_page.png")
    pg.evaluate("()=>{I18N.set('en'); dispatchEvent(new Event('langue'))}"); pg.wait_for_timeout(300)
    en = pg.locator("#dlg").inner_text()
    check("Security log" in en or "Not installed" in en or "Optional" in en, "page traduite en anglais")
    # 4. installation refusée (fichier non signé) : message clair, fenêtre de progression refermée
    r = pg.evaluate("""async()=>{ try { await installExtension({id:'',titre:'x'}, {data: btoa('zz'), desc: btoa('{}')}); return 'accepté' } catch(e) { return e.message + '|' + document.getElementById('overlay').hidden } }""")
    check(r != "accepté" and r.endswith("|true"), "un fichier non signé est refusé avec un message, sans rester bloqué")
    check(any("refusée" in j["evt"] for j in json.loads(pg.evaluate("async()=>JSON.stringify((await api('ext_list')).journal)"))), "le refus est inscrit au journal de sécurité")
    check(not errs, "aucune erreur JavaScript")
    if errs: print(errs)
    b.close()
print(bad or "extensions (interface) : tout est bon")
sys.exit(1 if bad else 0)
