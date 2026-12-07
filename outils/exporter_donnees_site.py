"""Exporte les données du site (fonctions, catégories, nouveautés) dans site/donnees.json.
À lancer sur votre PC (il faut numpy) quand la documentation change ; le fichier est publié avec le dépôt,
pour que la fabrication du site sur GitHub n'ait besoin de rien installer. Usage : python outils/exporter_donnees_site.py"""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from minilab import fiches, sorties, exercices

def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout

english = {}
src = open(os.path.join(ROOT, "ui", "anglais.js"), encoding="utf-8").read()
for m in re.finditer(r'^"((?:[^"\\]|\\.)*)": "((?:[^"\\]|\\.)*)",?$', src, re.M):
    english[json.loads('"%s"' % m.group(1))] = json.loads('"%s"' % m.group(2))

funcs = {}
for name, f in sorted(fiches.FUNCTIONS.items()):
    g = f.get("guide") or {}
    funcs[name] = {"cat": f["cat"], "syntax": f["syntax"], "fr": f["fr"], "en": f["en"], "example": f.get("example", ""),
                   "out": sorties.SORTIES.get(f.get("example", ""), ""), "see": f.get("see", []),
                   "but": g.get("but"), "formes": g.get("formes", []), "pas": g.get("pas", []), "erreurs": g.get("erreurs", [])}
    for k in ("inputs", "outputs", "pitfalls"):
        if f.get(k): funcs[name][k] = f[k]

releases = []
for br in ["dev-1.2.5", "dev-1.2.6", "dev-1.2.7", "dev-1.2.8", "dev-1.2.9"]:
    raw = git("show", br + ":version.json")
    if not raw:
        continue
    v = json.loads(raw)
    date = git("log", "-1", "--format=%cs", br).strip()
    items = []
    for c in v.get("changes", []):
        m = re.match(r"\[(nouveau|amélioré|corrigé)\] (.*?) ?: (.*)", c)
        kind, title, text = (m.groups() if m else ("amélioré", "", c))
        items.append({"kind": kind, "fr": [title, text], "en": [english.get(title, title), english.get(text, text)]})
    releases.append({"version": v["version"], "date": date, "notes": v["notes"], "notes_en": english.get(v["notes"], v["notes"]), "items": items})
releases.reverse()

out = {"version": json.load(open(os.path.join(ROOT, "version.json"), encoding="utf-8"))["version"],
       "categories": [list(c) for c in fiches.CATEGORIES], "functions": funcs, "releases": releases,
       "exercises": len(exercices.EXERCICES)}
json.dump(out, open(os.path.join(ROOT, "site", "donnees.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(funcs), "fonctions,", len(releases), "versions,", out["exercises"], "exercices")
