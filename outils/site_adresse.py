"""Prépare le site à publier : python outils/site_adresse.py https://adresse-de-votre-site  -> dossier site-pret/ (à envoyer tel quel)."""
import os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) != 2 or not sys.argv[1].startswith("https://"):
    sys.exit("Usage : python outils/site_adresse.py https://adresse-de-votre-site")
if not os.path.isdir(os.path.join(ROOT, "site-genere")):
    sys.exit("Lancez d'abord : python outils/generer_site.py")
url = sys.argv[1].rstrip("/")
out = os.path.join(ROOT, "site-pret")
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(os.path.join(ROOT, "site-genere"), out)
for folder, _, files in os.walk(out):
    for name in files:
        if name.endswith((".html", ".xml", ".txt")):
            path = os.path.join(folder, name)
            text = open(path, encoding="utf-8").read().replace("{{URL}}", url)
            open(path, "w", encoding="utf-8").write(text)
print("Prêt :", out)
