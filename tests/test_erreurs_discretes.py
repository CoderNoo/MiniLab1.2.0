"""Code inachevé : pas de bandeau rouge pendant la frappe ni sur la ligne en cours, mais un soulignement discret."""
import os,sys,tempfile,threading
os.environ["MINILAB_DATA"]=tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"]="1"
open(os.environ["MINILAB_DATA"]+"/reglages.json","w").write('{"schema":3,"langue":"fr","accueil":false,"visite":true,"theme":"clair"}')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.serveur import make_server
srv,url=make_server([]); threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1200,"height":700}); pg.goto(url); pg.wait_for_timeout(2000)
    pg.evaluate("()=>{const d=document.getElementById('dlg'); if(d.open) d.close();}")
    pg.click("#src"); pg.keyboard.type("a = 1;\nb = (a + ",delay=20)
    st=lambda: pg.evaluate("()=>({panel:!document.getElementById('problems').hidden, le:document.querySelectorAll('#hl .le').length})")
    a=st(); pg.wait_for_timeout(2200); c=st()
    pg.keyboard.press("Control+Home"); pg.wait_for_timeout(500); e=st(); b.close()
ok = (not a["panel"] and a["le"] == 0) and (not c["panel"] and c["le"] == 1) and (e["panel"] and e["le"] == 1)
print("erreurs discretes pendant la frappe :", "OK" if ok else f"ECHEC {a} {c} {e}"); sys.exit(0 if ok else 1)
