"""Contrôle d'intégrité : compare les fichiers du programme à la liste d'empreintes SHA-256 publiée avec la version.
Détecte un fichier abîmé, manquant, ajouté ou modifié par erreur (disque défectueux, copie interrompue, antivirus).
Limite : un programme malveillant qui aurait déjà tous les droits sur votre disque pourrait aussi modifier la liste ;
la vraie protection contre un fichier piégé est la signature, vérifiée avant chaque installation."""
import hashlib
import json
import os
import re

CODE = re.compile(r"^(minilab/\w+\.py|ui/\w+\.(html|js|css|png|ico))$")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def code_files(root):
    found = []
    for folder in ("minilab", "ui"):
        base = os.path.join(root, folder)
        if os.path.isdir(base):
            found += [f"{folder}/{n}" for n in sorted(os.listdir(base)) if os.path.isfile(os.path.join(base, n)) and CODE.match(f"{folder}/{n}")]
    return found


def file_list(root):
    """Dictionnaire chemin → empreinte, pour inscrire dans version.json au moment de la fabrication de la mise à jour."""
    return {name: sha256_file(os.path.join(root, name)) for name in code_files(root)}


def verify(root):
    """Résultat : {version, listed, ok, damaged[], missing[], extra[], available}."""
    try:
        with open(os.path.join(root, "version.json"), encoding="utf-8-sig") as f:
            info = json.load(f)
    except (OSError, ValueError):
        return {"available": False, "version": "?", "reason": "version.json illisible"}
    expected = info.get("fichiers")
    if not isinstance(expected, dict) or not expected:
        return {"available": False, "version": str(info.get("version", "?")), "reason": "liste d'empreintes absente (copie de développement ou version ancienne)"}
    damaged, missing = [], []
    for name, digest in expected.items():
        path = os.path.join(root, name)
        if not os.path.isfile(path):
            missing.append(name)
        elif sha256_file(path) != digest:
            damaged.append(name)
    extra = [n for n in code_files(root) if n not in expected]
    return {"available": True, "version": str(info.get("version", "?")), "listed": len(expected), "ok": len(expected) - len(damaged) - len(missing),
            "damaged": damaged, "missing": missing, "extra": extra}
