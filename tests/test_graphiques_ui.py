"""Graphiques : tracés en un clic, mise en forme, figures, zoom, export PNG/SVG/PDF (vrai navigateur)."""
import base64, os, sys, tempfile, threading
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
    ev("()=>document.querySelector('[data-tab=graphiques]').click()")
    ev("()=>{run('y=[1 4 9 16 25]; M=magic(5);',{})}"); pg.wait_for_timeout(1500)
    for k, btn in [("courbe", "gPlot"), ("barres", "gBar"), ("camembert", "gPie"), ("aires", "gArea")]:
        ev("()=>{figures.clear(); $('figures').hidden = true; $('gVar').value='y'}")
        ev(f"()=>document.getElementById('{btn}').click()"); pg.wait_for_timeout(1800)
        check(f"tracé « {k} » : une figure s'affiche", ev("()=>!$('figures').hidden && figures.size>=1"))
    ev("()=>{$('gVar').value='M'}")
    for k, btn in [("surface", "gSurf"), ("contours", "gContour")]:
        ev(f"()=>document.getElementById('{btn}').click()"); pg.wait_for_timeout(2000)
        check(f"tracé « {k} » sur une matrice", ev("()=>!$('figures').hidden"))
    for fmt, magic in [("png", b"\x89PNG"), ("svg", b"<?xml"), ("pdf", b"%PDF")]:
        r = ev("async(f)=>api('figexport',{number:figCurrent,format:f})", fmt)
        raw = base64.b64decode(r["data"]); check(f"export {fmt.upper()}", raw[:len(magic)] == magic or (fmt == "svg" and b"<svg" in raw[:400]))
    try: ev("async()=>api('figexport',{number:figCurrent,format:'exe'})"); check("format inconnu refusé", False)
    except Exception: check("format inconnu refusé", True)
    ev("()=>{window.figureActions.fit()}"); z0 = ev("()=>document.getElementById('figZoom').textContent")
    ev("()=>document.getElementById('figIn').click()"); z1 = ev("()=>document.getElementById('figZoom').textContent")
    check("zoom avant change le pourcentage", z0 != z1)
    n0 = ev("()=>figures.size"); ev("()=>document.getElementById('gCloseOne').click()"); pg.wait_for_timeout(800)
    check("fermer la figure courante", ev("()=>figures.size") == n0 - 1)
    ev("()=>{run('x=0:0.1:6; plot(x,sin(x))',{})}"); pg.wait_for_timeout(1500)
    ev("()=>{run('title(\\'essai\\'); xlabel(\\'x\\'); legend(\\'sin\\'); axis([0 6 -1 1]); set(gca,\\'YScale\\',\\'linear\\'); colormap(\\'jet\\'); subplot(2,1,1)',{})}"); pg.wait_for_timeout(1500)
    print("   console:", repr(ev("()=>document.getElementById('out').textContent.slice(-250)")))
    check("mise en forme : aucune erreur dans la console", "✘" not in ev("()=>document.getElementById('out').textContent") and "rreur" not in ev("()=>document.getElementById('out').textContent.slice(-300)"))
    m = ev("""()=>{const t=document.getElementById('figView'); const r=t.getBoundingClientRect(); t.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true,clientX:r.left+5,clientY:r.top+5})); return [...document.querySelectorAll('#ctx .ml')].map(x=>x.textContent)}""")
    check("clic droit sur la figure : copier, PNG, SVG, PDF, zoom", all(any(w in i for i in m) for w in ("Copier", "PNG", "SVG", "PDF", "Zoom")))
    check("aucune erreur JavaScript", not errs)
    for e in errs[:5]: print("JS:", e)
    b.close()
print(f"{len(bad)} échec(s)" if bad else "graphiques : tout est bon"); sys.exit(1 if bad else 0)
