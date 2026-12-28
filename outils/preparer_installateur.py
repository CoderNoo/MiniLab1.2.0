"""Prépare publication/installateur.json, à signer avec outils/signature.html comme un manifest.
Usage : python3 outils/preparer_installateur.py MiniLab-Setup.exe 1.3.5   (le fichier de la release setup-1.3.5)"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from minilab import base

chemin, version = sys.argv[1], sys.argv[2]
with open(chemin, "rb") as f:
    empreinte = hashlib.sha256(f.read()).hexdigest()
os.makedirs(os.path.join(ROOT, "publication"), exist_ok=True)
with open(os.path.join(ROOT, "publication", "installateur.json"), "w", encoding="utf-8") as f:
    json.dump({"version": version, "url": f"{base.RELEASES}{version}/{base.NOM}", "sha256": empreinte}, f, indent=1)
    f.write("\n")
print("publication/installateur.json écrit : à signer, puis à placer à la racine de main")
