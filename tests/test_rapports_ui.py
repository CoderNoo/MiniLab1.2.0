"""La fenêtre de consentement montre le contenu exact, et « Ne pas envoyer » n'envoie rien."""
import json
import os
import re
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
donnees = tempfile.mkdtemp()
rapport = {"format": 1, "empreinte": "0123456789abcdef", "version": "1.3.4", "systeme": "Linux", "python": "3.12", "installe": False,
           "origine": "moteur", "genre": "KeyError", "cadres": [{"fichier": "minilab/pdf.py", "ligne": 1, "fonction": "ecrire"}]}
with open(os.path.join(donnees, "rapports.json"), "w", encoding="utf-8") as f:
    json.dump([{"date": "2026-12-26", "fois": 1, "etat": "attente", "rapport": rapport}], f)
env = dict(os.environ, MINILAB_DATA=donnees, MINILAB_RAPPORT_URL="http://127.0.0.1:9/")
serveur = subprocess.Popen([sys.executable, os.path.join(RACINE, "minilab.py"), "--sans-fenetre"], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, env=env, cwd=tempfile.mkdtemp())
adresse = re.search(r"http://\S+", serveur.stdout.readline()).group(0)
try:
    with sync_playwright() as p:
        page = p.chromium.launch().new_page(viewport={"width": 1100, "height": 800})
        page.goto(adresse)
        page.wait_for_timeout(1500)
        page.evaluate("document.getElementById('welcome')?.remove(); if (document.getElementById('dlg').open) document.getElementById('dlg').close(); void offerReports()")
        page.wait_for_selector("#dlg[open] details", timeout=10000)
        page.click("#dlg summary")
        texte = page.inner_text("#dlg")
        assert "minilab/pdf.py" in texte and "0123456789abcdef" in texte, texte
        if os.environ.get("CAPTURE"):
            page.screenshot(path=os.environ["CAPTURE"])
        page.click("#dlg .actions button >> nth=1")          # « Ne pas envoyer » (libellé selon la langue)
        page.wait_for_timeout(800)
        with open(os.path.join(donnees, "rapports.json"), encoding="utf-8") as f:
            assert json.load(f)[0]["etat"] == "refuse"
        print("consentement : tout est bon")
finally:
    serveur.terminate()
