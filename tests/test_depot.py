"""Dépôt : le fichier de mise à jour annoncé existe, et les anciens ne s'empilent pas (la courante et la précédente au plus)."""
import glob, hashlib, json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
m = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
zips = glob.glob(os.path.join(ROOT, "mises-a-jour", "*.zip"))
bad = []
def check(name, ok):
    print(("OK    " if ok else "ECHEC ") + name)
    if not ok: bad.append(name)
cible = os.path.join(ROOT, m["url"])
check("le zip annoncé par manifest.json existe", os.path.isfile(cible))
check("son empreinte correspond", os.path.isfile(cible) and hashlib.sha256(open(cible, "rb").read()).hexdigest() == m["sha256"])
check("au plus deux fichiers de mise à jour (sinon : git rm les plus anciens)", len(zips) <= 2)
site = json.load(open(os.path.join(ROOT, "site", "donnees.json"), encoding="utf-8"))
courante = json.load(open(os.path.join(ROOT, "version.json"), encoding="utf-8"))["version"]
check("le site annonce la version en cours (sinon : python3 outils/exporter_donnees_site.py)", site["releases"][0]["version"] == courante)
print(f"{len(bad)} échec(s)" if bad else "dépôt : tout est bon"); sys.exit(1 if bad else 0)
