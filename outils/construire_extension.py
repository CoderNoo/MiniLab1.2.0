"""Construit l'archive de l'extension « Calcul symbolique » à partir des roues officielles de SymPy et mpmath.

Usage : python3 outils/construire_extension.py [dossier_des_roues] [dossier_de_sortie]
  Les roues (sympy-*.whl, mpmath-*.whl) se téléchargent avec : pip download sympy -d roues
Sortie : MiniLab_ext_symbolique_<version>.zip + symbolique.json (description NON signée, à signer avec outils/signature.html).
Publication : téléverser le zip comme fichier d'une « Release » GitHub nommée ext-symbolique-<version>, puis placer
symbolique.json signé dans le dossier extensions/ du dépôt.
"""
import glob
import hashlib
import json
import os
import re
import sys
import zipfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
from minilab import extensions  # noqa: E402

ID, VERSION = "symbolique", "1.0"
# Parties de SymPy qui ne servent pas au calcul de MiniLab (tests, essais de vitesse, compilation, logiciels externes, graphiques 3D…).
EXCLUS = ("/tests/", "/testing/", "/benchmarks/", "sympy/parsing/autolev/", "sympy/parsing/latex/", "sympy/parsing/c/", "sympy/parsing/fortran/",
          "sympy/utilities/_compilation/", "sympy/utilities/autowrap", "sympy/physics/", "sympy/diffgeom/", "sympy/vector/", "sympy/categories/",
          "sympy/crypto/", "sympy/liealgebras/", "sympy/unify/", "sympy/codegen/", "sympy/this.py", "isympy.py",
          "sympy/plotting/pygletplot/", "sympy/printing/llvmjitcode", "sympy/plotting/experimental_lambdify", "sympy/utilities/matchpy_connector")
GARDES = ("sympy/physics/__init__.py", "sympy/physics/units/", "sympy/physics/matrices.py")      # simplify() en a besoin
LICENCES = {"sympy": "sympy-1.14.0.dist-info/licenses/LICENSE", "mpmath": "mpmath-1.3.0.dist-info/LICENSE"}


def main(roues, sortie):
    fichiers, licences = {}, {}
    for roue in sorted(glob.glob(os.path.join(roues, "*.whl"))):
        z = zipfile.ZipFile(roue)
        for i in z.infolist():
            nom = i.filename
            if i.is_dir():
                continue
            if "dist-info/" in nom or ".data/" in nom:
                if re.search(r"(LICENSE|AUTHORS)", nom.split("/")[-1]) and "dist-info" in nom:
                    licences[nom.split(".dist-info")[0].split("-")[0] + "_" + nom.split("/")[-1]] = z.read(nom)
                continue
            if ("/tests/" in "/" + nom or "/testing/" in "/" + nom or (any(x in "/" + nom for x in EXCLUS) and not any(nom.startswith(g) for g in GARDES))) or not nom.endswith(".py") or nom.endswith("conftest.py"):
                continue
            fichiers["lib/" + nom] = z.read(nom)
    # Seul remplacement d'un fichier d'origine : le tracé 3D interactif (pyglet, ctypes, eval) est retiré, MiniLab a ses propres graphiques.
    fichiers["lib/sympy/plotting/pygletplot/__init__.py"] = (
        "class PygletPlot:\n    def __init__(self, *args, **kwargs):\n"
        "        raise NotImplementedError('Trace interactif retire dans MiniLab.')\n").encode("ascii")
    for nom, data in licences.items():
        fichiers["LICENCES/" + nom + ".txt"] = data
    fichiers["glue.py"] = open(os.path.join(RACINE, "extensions_src", "symbolique", "glue.py"), "rb").read()
    c = extensions.CONNUES[ID]
    meta = {"format": 1, "id": ID, "version": VERSION, "titre": c["titre"], "description": c["description"],
            "licence": "BSD-3-Clause (SymPy, mpmath)", "modules": ["sympy", "mpmath"], "fonctions": c["fonctions"],
            "surcharges": c["surcharges"], "permissions": {"reseau": False, "fichiers": False, "processus": False},
            "fichiers": {n: hashlib.sha256(d).hexdigest() for n, d in sorted(fichiers.items())}, "minilab_min": "1.3.3"}
    os.makedirs(sortie, exist_ok=True)
    zip_path = os.path.join(sortie, f"MiniLab_ext_{ID}_{VERSION}.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr(zipfile.ZipInfo("extension.json", (2020, 1, 1, 0, 0, 0)), json.dumps(meta, ensure_ascii=False, indent=1), zipfile.ZIP_DEFLATED, 9)
        for n, d in sorted(fichiers.items()):
            z.writestr(zipfile.ZipInfo(n, (2020, 1, 1, 0, 0, 0)), d, zipfile.ZIP_DEFLATED, 9)
    data = open(zip_path, "rb").read()
    extensions.valider(data, ID)                       # l'archive doit passer toutes les barrières avant d'être proposée
    url = f"https://github.com/CoderNoo/MiniLab1.2.0/releases/download/ext-{ID}-{VERSION}/MiniLab_ext_{ID}_{VERSION}.zip"
    desc = {"id": ID, "version": VERSION, "notes": c["description"], "url": url, "sha256": hashlib.sha256(data).hexdigest()}
    with open(os.path.join(sortie, f"{ID}.json"), "w", encoding="utf-8") as f:
        json.dump(desc, f, ensure_ascii=False, indent=2)
    print(f"{zip_path} : {len(data) / 1e6:.1f} Mo, {len(fichiers)} fichiers, contrôles réussis")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "roues", sys.argv[2] if len(sys.argv) > 2 else "publication/extensions")
