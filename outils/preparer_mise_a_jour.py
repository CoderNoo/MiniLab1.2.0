"""Fabrique les deux fichiers à publier pour une mise à jour :
    mises-a-jour/MiniLab_maj_X.Y.Z.zip  et  manifest.json   (dans le dossier « publication »,
à copier tel quel à la racine du dépôt ; manifest.json doit toujours rester à la racine).
Usage :  python outils/preparer_mise_a_jour.py
"""
import sys
import hashlib
import json
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "publication")

with open(os.path.join(ROOT, "version.json"), encoding="utf-8") as f:
    info = json.load(f)
os.makedirs(os.path.join(OUT, "mises-a-jour"), exist_ok=True)
name = f"MiniLab_maj_{info['version']}.zip"
path = os.path.join(OUT, "mises-a-jour", name)
sys.path.insert(0, ROOT)
from minilab import integrite
with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:        # code seulement, aucune donnée
    # version.json embarque la liste des empreintes de tous les fichiers du programme (contrôle d'intégrité dans l'application)
    z.writestr("version.json", json.dumps({**info, "fichiers": integrite.file_list(ROOT)}, ensure_ascii=False, indent=1))
    for folder, ext in (("minilab", (".py",)), ("ui", (".html", ".js", ".css", ".png", ".ico"))):
        for file in sorted(os.listdir(os.path.join(ROOT, folder))):
            if file.endswith(ext):
                z.write(os.path.join(ROOT, folder, file), f"{folder}/{file}")
with open(path, "rb") as f:
    digest = hashlib.sha256(f.read()).hexdigest()
with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({**info, "url": "mises-a-jour/" + name, "sha256": digest}, f, ensure_ascii=False, indent=2)
print("Créé dans", OUT, ":", name, "et manifest.json")
