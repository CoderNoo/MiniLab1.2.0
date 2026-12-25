"""Régénère les captures du site (site/img/capture-*.png) à partir de l'interface actuelle de MiniLab.
Usage : python3 outils/captures_site.py   (nécessite Playwright + Chromium ; aucune donnée n'est envoyée)."""
import io, os, sys, tempfile, threading
from PIL import Image
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
open(os.environ["MINILAB_DATA"] + "/reglages.json", "w").write('{"schema":3,"langue":"fr","accueil":false,"visite":true,"theme":"clair"}')
sys.path.insert(0, RACINE)
from minilab.serveur import make_server
from playwright.sync_api import sync_playwright
SORTIE = os.path.join(RACINE, "site", "img")
CODE = """% Oscillateur amorti
t = linspace(0, 10, 400);
for k = 1:3
    w = 2*k;
    y = exp(-0.3*t) .* cos(w*t);
    plot(t, y); hold on
end
title('Oscillations amorties'); xlabel('t (s)'); grid on
A = magic(4);
valeurs = eig(A);
disp(valeurs')
"""
srv, url = make_server([]); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 772}, device_scale_factor=2); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(url); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const d=document.getElementById('dlg'); if(d.open) d.close();}")
    def onglet(n): pg.click(f'#menu button[data-tab="{n}"]'); pg.wait_for_timeout(300)
    def snap(nom):                          # .webp net (1920 px) pour l'accueil, .png 1280 px pour le partage et la page Apprendre
        pg.wait_for_timeout(500)
        im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
        im.resize((1920, 1158), Image.LANCZOS).save(f"{SORTIE}/capture-{nom}.webp", "WEBP", quality=86, method=6)
        im.resize((1280, 772), Image.LANCZOS).save(f"{SORTIE}/capture-{nom}.png", optimize=True)
    def cmd(c): pg.fill("#cmd", c); pg.press("#cmd", "Enter"); pg.wait_for_timeout(500)
    # le script est enregistré dans un dossier temporaire pour pouvoir l'exécuter sans boîte « Enregistrer sous »
    d = tempfile.mkdtemp(); open(d + "/oscillations.m", "w").write(CODE)
    cmd("cd('" + d + "')"); pg.wait_for_timeout(800)
    pg.dblclick("#files >> text=oscillations.m"); pg.wait_for_timeout(800)
    for c in ("A = magic(4);", "x = linspace(0,1,5);", "T = table((1:3)',[2.5;3.1;4.7],'VariableNames',{'n','valeur'});", "moyenne = mean(A(:))"): cmd(c)
    onglet("execution"); pg.click("#bRun"); pg.wait_for_timeout(6500)
    snap("editeur")
    pg.click("#figClose"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const d=document.getElementById('dlg'); if(d.open) d.close();}")
    onglet("debogage"); snap("debogage")
    onglet("exercices"); pg.click("#xNext") if pg.query_selector("#xNext") else None; pg.wait_for_timeout(600); snap("exercices")
    onglet("donnees"); snap("donnees")
    onglet("aide"); pg.click("#bDocs"); pg.wait_for_timeout(2000); snap("documentation")
    b.close()
print("captures écrites", errs)
