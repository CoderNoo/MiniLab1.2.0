"""Le bouton « Exporter en PDF » de la documentation crée un vrai fichier PDF."""
import glob
import os
import re
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ, MINILAB_HOME=tempfile.mkdtemp())
dossier = tempfile.mkdtemp()
serveur = subprocess.Popen([sys.executable, os.path.join(RACINE, "minilab.py"), "--sans-fenetre"], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, env=env, cwd=dossier)
adresse = re.search(r"http://\S+", serveur.stdout.readline()).group(0)
try:
    with sync_playwright() as p:
        page = p.chromium.launch().new_page()
        page.goto(adresse)
        page.wait_for_timeout(1500)
        page.evaluate("document.getElementById('welcome')?.remove(); api('run', {code: \"cd('%s')\", libs: []})" % dossier.replace("\\", "/"))
        page.wait_for_timeout(800)
        page.evaluate("openDocs('linspace')")
        page.click("#docs .bar button >> nth=0")
        page.wait_for_selector("#dlg[open]")
        fichiers = glob.glob(os.path.join(dossier, "*.pdf"))
        assert fichiers, page.inner_text("#dlg")
        with open(fichiers[0], "rb") as f:
            assert f.read(5) == b"%PDF-"
        print("export PDF : tout est bon —", os.path.basename(fichiers[0]))
finally:
    serveur.terminate()
