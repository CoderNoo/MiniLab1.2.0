"""Menus clic droit : chaque zone propose les entrées prévues, et les actions sûres fonctionnent (vrai navigateur)."""
import os, sys, tempfile, threading
try:
    import playwright
except ImportError:
    print("Playwright absent : test ignoré"); raise SystemExit(0)
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); open(os.environ["MINILAB_DATA"] + "/reglages.json", "w").write('{"schema": 3, "langue": "fr", "accueil": false, "visite": true}'); os.environ["MINILAB_SANS_FENETRE"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.serveur import make_server
srv, url = make_server([]); threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
work = tempfile.mkdtemp(); open(work + "/a.m", "w").write("x=1;\n")
bad = []
def check(name, ok):
    print(("OK    " if ok else "ECHEC ") + name)
    if not ok: bad.append(name)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1400, "height": 850}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(2500)
    ev = pg.evaluate
    ev("()=>{for (const b of document.querySelectorAll('button')) if (/Passer|Skip/.test(b.textContent)) b.click()}")
    def menu(selector, index=0):
        if not ev(f"()=>!!document.querySelectorAll({selector!r})[{index}]"):
            print("  (élément introuvable :", selector, ")"); return []
        ev(f"()=>{{const t=document.querySelectorAll({selector!r})[{index}]; const r=t.getBoundingClientRect(); t.dispatchEvent(new MouseEvent('contextmenu',{{bubbles:true,cancelable:true,clientX:r.left+5,clientY:r.top+5}}))}}")
        pg.wait_for_timeout(150)
        return ev("()=>[...document.querySelectorAll('#ctx .ml')].map(x=>x.textContent)")
    def has(items, *wanted):
        return all(any(w in i for i in items) for w in wanted)
    ev(f"()=>{{chdir({work!r})}}"); pg.wait_for_timeout(800)
    ev("()=>{src.value='function r = dbl(x)\\n r = 2*x;\\nend\\ny = dbl(3)'; src.dispatchEvent(new Event('input')); doc().content=src.value; src.focus(); src.setSelectionRange(src.value.length-4, src.value.length-4)}")
    m = menu("#src"); check("éditeur : annuler, copier, exécuter, point d'arrêt, indenter", has(m, "Annuler la modification", "Copier", "Exécuter", "Point d'arrêt", "Indenter"))
    check("éditeur : aller à la définition d'une fonction du fichier", has(menu("#src"), "définition"))
    m = menu("#tabs .tab"); check("onglet : enregistrer, fermer, dossier", has(m, "Enregistrer", "Fermer"))
    ev("()=>{run('A=[1 2;3 4]; B=7;',{})}"); pg.wait_for_timeout(1500)
    m = menu("#vars tbody tr"); check("variable : tracer, dupliquer, renommer, .mat, supprimer", has(m, "Tracer", "Dupliquer", "Renommer", ".mat", "Supprimer"))
    m = menu("#files li", 1); check("fichiers : renommer, corbeille, nouveau", has(m, "Renommer", "corbeille", "Nouveau fichier"))
    m = menu("#out"); check("console : copier tout, effacer", has(m, "Copier toute", "Effacer"))
    ev("()=>{run('disp(5)',{record:true})}"); pg.wait_for_timeout(800)
    m = menu("#history li"); check("historique : insérer, exécuter, copier", has(m, "Insérer", "Exécuter", "Copier"))
    # action : nouveau fichier via l'API sûre
    r = ev("async()=>api('fsop',{op:'newfile',path:%r,name:'neuf'})" % work); check("API nouveau fichier", r.get("path", "").endswith("neuf.m") and os.path.exists(work + "/neuf.m"))
    r = ev("async()=>api('fsop',{op:'trash',path:%r})" % (work + "/neuf.m")); check("API corbeille : fichier déplacé, pas détruit", not os.path.exists(work + "/neuf.m") and os.path.exists(r["path"]))
    r = ev("async()=>{try{await api('fsop',{op:'rename',path:%r,name:'../x.m'});return {}}catch(e){return {error:e.message}}}" % (work + "/a.m")); check("renommer refuse un nom dangereux", "error" in r and os.path.exists(work + "/a.m"))
    check("aucune erreur JavaScript", not errs)
    for e in errs[:5]: print("JS:", e)
    b.close()
print(f"{len(bad)} échec(s)" if bad else "menus clic droit : tout est bon"); sys.exit(1 if bad else 0)
