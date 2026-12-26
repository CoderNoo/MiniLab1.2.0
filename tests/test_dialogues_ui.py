"""Les boîtes de dialogue d'un script s'affichent dans la fenêtre et renvoient la réponse."""
import os
import re
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ, MINILAB_HOME=tempfile.mkdtemp())
serveur = subprocess.Popen([sys.executable, os.path.join(RACINE, "minilab.py"), "--sans-fenetre"], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, env=env, cwd=env["MINILAB_HOME"])
adresse = re.search(r"http://\S+", serveur.stdout.readline()).group(0)
try:
    with sync_playwright() as p:
        page = p.chromium.launch().new_page()
        erreurs = []
        page.on("pageerror", lambda e: erreurs.append(str(e)))
        page.goto(adresse)
        page.wait_for_timeout(1500)
        page.evaluate("document.getElementById('welcome')?.remove()")

        def lancer(code):
            page.wait_for_function("() => !busy && !document.getElementById('dlg').open")
            page.evaluate("c => run(c, {echo: false})", code)
            page.wait_for_selector("#dlg[open] .script-dialog")

        def sortie(attendu):
            page.wait_for_function("t => document.body.innerText.includes(t)", arg=attendu)

        lancer("r = inputdlg({'Entrez n'}, 'Saisie', 1, {'4'}); fprintf('n vaut %s\\n', r{1})")
        page.fill("#dlg input", "<b>7</b>")
        page.click("#dlg button:has-text('OK')")
        sortie("n vaut <b>7</b>")
        lancer("c = questdlg('Continuer ?', 'Question', 'Oui', 'Non', 'Oui'); fprintf('choix %s\\n', c)")
        page.click("#dlg button:has-text('Non')")
        sortie("choix Non")
        lancer("[k, ok] = listdlg('ListString', {'A', 'B', 'C'}); fprintf('liste %d %d\\n', k, ok)")
        page.select_option("#dlg select", ["1"])
        page.click("#dlg button:has-text('OK')")
        sortie("liste 2 1")
        lancer("r = inputdlg('x'); fprintf('vide %d\\n', isempty(r))")
        page.click("#dlg .actions button >> nth=1")  # Annuler (le libellé suit la langue)
        sortie("vide 1")
        assert not erreurs, erreurs
        print("boîtes de dialogue : tout est bon")
finally:
    serveur.terminate()
