"""Recherche dans les Paramètres : filtre, message « aucun résultat », retour à l'état normal."""
import os,sys,tempfile,threading
os.environ["MINILAB_DATA"]=tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"]="1"
open(os.environ["MINILAB_DATA"]+"/reglages.json","w").write('{"schema":3,"langue":"fr","accueil":false,"visite":true,"theme":"clair"}')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.serveur import make_server
srv,url=make_server([]); threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1200,"height":760}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); pg.goto(url); pg.wait_for_timeout(2000)
    pg.evaluate("()=>{const d=document.getElementById('dlg'); if(d.open) d.close();}")
    pg.click("#bSettings"); pg.wait_for_timeout(500)
    vis=lambda: pg.evaluate("()=>[...document.querySelectorAll('.settings .pages section')].map(s=>[...s.children].filter(c=>!c.hidden&&c.offsetParent).length)")
    base=vis()
    pg.fill(".settings-search","mémoire"); pg.wait_for_timeout(200); q1=vis()
    pg.fill(".settings-search","zzzz"); pg.wait_for_timeout(200); none=pg.evaluate("()=>!document.querySelector('.none').hidden")
    pg.fill(".settings-search",""); pg.wait_for_timeout(200); back=vis()
    b.close()
ok = base[0] > 1 and sum(q1) == 1 and q1[1] == 1 and none and back == base and not errs
print("recherche dans les paramètres :", "OK" if ok else f"ECHEC {base} {q1} {none} {back} {errs}"); sys.exit(0 if ok else 1)
