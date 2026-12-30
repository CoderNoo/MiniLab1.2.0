"""Une mise à jour s'exécute sur l'installation Windows déjà en place : un module Python qu'elle n'embarque
pas ferait écarter toute la mise à jour. Avant d'ajouter un nom ici, essayez-le sur la base 1.2.1."""
import ast
import glob
import os
import sys

CONNUS = {"ast", "base64", "calendar", "compileall", "contextlib", "csv", "ctypes", "datetime", "difflib", "faulthandler", "fnmatch", "fractions", "hashlib", "http.client", "http.server", "importlib", "io", "itertools", "json", "math", "os", "platform", "queue", "re", "resource", "secrets", "shutil", "stat", "string", "struct", "subprocess", "sys", "sysconfig", "tempfile", "textwrap", "threading", "time", "traceback", "urllib.error", "urllib.parse", "urllib.request", "uuid", "webbrowser", "winreg", "xml.etree", "xml.sax.saxutils", "zipfile", "zlib"}

racine = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "minilab")
nouveaux = []
for fichier in glob.glob(os.path.join(racine, "*.py")):
    with open(fichier, encoding="utf-8") as f:
        arbre = ast.parse(f.read())
    for n in ast.walk(arbre):
        noms = [a.name for a in n.names] if isinstance(n, ast.Import) else \
            [n.module] if isinstance(n, ast.ImportFrom) and not n.level else []
        nouveaux += [f"{os.path.basename(fichier)} : {x}" for x in noms
                     if x.split(".")[0] in sys.stdlib_module_names and x not in CONNUS]
assert not nouveaux, f"module(s) à vérifier sur la base installée : {nouveaux}"
print("imports compatibles avec la base installée")
