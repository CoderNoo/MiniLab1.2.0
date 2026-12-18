"""Dernier contrôle avant de publier une mise à jour :  python3 outils/verifier_publication.py [dossier]
Le dossier contient manifest.json et mises-a-jour/MiniLab_maj_X.Y.Z.zip (par défaut : la racine du dépôt).
Vérifie : empreinte, contenu de l'archive = sources, signature valide, clés présentes, aucune donnée personnelle."""
import hashlib
import json
import os
import re
import sys
import zipfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
from minilab import signature  # noqa: E402

dossier = sys.argv[1] if len(sys.argv) > 1 else RACINE
problemes = []


def verifier(condition, texte):
    print(("OK    " if condition else "ÉCHEC ") + texte)
    if not condition:
        problemes.append(texte)


info = json.load(open(os.path.join(dossier, "manifest.json"), encoding="utf-8"))
archive_path = os.path.join(dossier, info["url"])
verifier(os.path.exists(archive_path), f"archive présente : {info['url']}")
if os.path.exists(archive_path):
    data = open(archive_path, "rb").read()
    verifier(hashlib.sha256(data).hexdigest() == info["sha256"].lower(), "empreinte SHA-256 conforme au manifest.json")
    z = zipfile.ZipFile(archive_path)
    ecarts = [n for n in z.namelist() if n != "version.json" and open(os.path.join(RACINE, n), "rb").read() != z.read(n)]
    fiche = json.loads(z.read("version.json"))
    if "fichiers" in fiche:          # versions 1.2.9 et suivantes : la liste d'empreintes doit correspondre au contenu
        ecarts += [n for n in z.namelist() if n != "version.json" and fiche["fichiers"].get(n) != hashlib.sha256(z.read(n)).hexdigest()]
        source = json.load(open(os.path.join(RACINE, "version.json"), encoding="utf-8"))
        ecarts += [k for k in ("version", "changes", "notes") if fiche.get(k) != source.get(k)]
    else:
        ecarts += [n for n in ["version.json"] if open(os.path.join(RACINE, n), "rb").read() != z.read(n)]
    verifier(not ecarts, "contenu de l'archive identique aux sources" + (f" (différences : {ecarts})" if ecarts else ""))
    motif = re.compile(rb"[\w.+-]+@[\w-]+\.[a-z]{2,}|ghp_\w+|github_pat_|/home/claude|claude\.ai/code|session_0")
    fuites = [n for n in z.namelist() if motif.search(z.read(n))]
    verifier(not fuites, "aucune adresse, jeton ou chemin personnel dans l'archive" + (f" : {fuites}" if fuites else ""))
    version = json.loads(z.read("version.json"))["version"]
    verifier(version == info["version"], f"version de l'archive = {info['version']}")
verifier(signature.enabled(), "les deux clés publiques sont intégrées au programme")
sig = bytes.fromhex(info.get("signature", "")) if re.fullmatch(r"[0-9a-f]{128}", info.get("signature", "")) else b""
cle = bytes.fromhex(signature.CLE_SIGNATURE) if signature.enabled() else b""
verifier(bool(sig) and signature.verify(cle, signature.update_message(info["version"], info["url"], info["sha256"]), sig),
         "signature du manifest.json valide")
# la page « Nouveautés » du site vient de site/donnees.json : elle doit déjà contenir cette version
try:
    donnees_site = json.load(open(os.path.join(RACINE, "site", "donnees.json"), encoding="utf-8"))
    derniere = donnees_site["releases"][0]["version"] if donnees_site.get("releases") else None
except (OSError, ValueError):
    derniere = None
verifier(derniere == info["version"], f"page Nouveautés du site à jour (version {derniere}) : sinon lancez python outils/exporter_donnees_site.py")
print("\n".join(problemes) or "Publication : tout est bon")
sys.exit(1 if problemes else 0)
