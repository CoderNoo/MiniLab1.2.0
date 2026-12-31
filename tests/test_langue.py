"""Signale les textes affichés qui n'ont pas encore de traduction anglaise (ui/anglais.js)."""
import ast
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from minilab.interpreteur import Interpreter     # charge toutes les fonctions
from minilab.fonctions import HELP
from minilab.fiches import FUNCTIONS

with open(os.path.join(ROOT, "ui", "anglais.js"), encoding="utf-8") as f:
    code = f.read()
TABLE = json.loads(code[code.index("{", code.index("window.ENGLISH")):code.rindex(";")])
FRENCH = re.compile(r"[éèêàçùîô«’]|\b(le|la|les|une|des|du|pas|est|Aucune?|Erreur|Fichier)\b")


def python_messages():
    for path in glob.glob(os.path.join(ROOT, "minilab", "*.py")):
        if path.endswith(("seance.py", "conseils.py", "ciblage_motifs.py", "fiches.py", "fiches_plus.py", "fiches_donnees.py", "explications.py", "sorties.py", "aide.py", "guides.py", "guides_langage.py", "exercices.py")):     # rapport, motifs, textes déjà bilingues
            continue
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        skip = set()
        for n in ast.walk(tree):
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(n) is not None:
                skip.add(id(n.body[0].value))
            if isinstance(n, ast.JoinedStr):
                skip.update(map(id, n.values))
            if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "builtin":
                skip.update(map(id, n.args))
        for n in ast.walk(tree):
            if isinstance(n, ast.JoinedStr):
                yield "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values)
            elif isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in skip:
                yield n.value


missing = {s.strip() for s in python_messages()
           if " " in s.strip() and "|" not in s and "\\" not in s and FRENCH.search(s) and s.strip() not in TABLE and re.search(r"[A-Za-zÀ-ÿ]{2}", s)}
# chaque fonction a sa fiche en français et en anglais
missing |= {"fiche absente : " + name for name in HELP if name not in FUNCTIONS}
with open(os.path.join(ROOT, "ui", "index.html"), encoding="utf-8") as f:
    html = f.read()
for text in re.findall(r'(?:title|placeholder)="([^"]+)"|>([^<>\n]+)<', html):
    value = (text[0] or text[1]).strip()
    if FRENCH.search(value) and value not in TABLE:
        missing.add(value)
for text in sorted(missing):
    print("sans traduction :", text)
print(f"{len(TABLE)} traductions, {len(missing)} texte(s) manquant(s)")

# les notes de version affichées dans « Quoi de neuf » doivent aussi être traduites
import re as _re
_v = json.load(open(os.path.join(os.path.dirname(__file__), "..", "version.json"), encoding="utf8"))
_miss = []
for _t in [_v["notes"]] + _v["changes"]:
    _t = _re.sub(r"^\[[^\]]+\]\s*", "", _t)
    for _part in (_t.split(" : ") if " : " in _t else [_t]):
        if _part.strip() and _part not in TABLE and _part.rstrip(".") not in TABLE:
            _miss.append(_part)
for _m in _miss:
    print("sans traduction (version.json) :", _m[:90])
assert not _miss, f"{len(_miss)} note(s) de version sans traduction"
