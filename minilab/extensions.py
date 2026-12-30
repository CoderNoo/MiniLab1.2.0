"""Extensions de MiniLab : des fonctions en plus, téléchargées seulement si on les demande (le zip de base reste léger).

Sécurité, en cinq barrières indépendantes (si l'une cède, les autres tiennent) :
  1. Signature de l'auteur sur l'archive (même clé que les mises à jour) et empreinte SHA-256 de l'archive.
  2. Contrôle de forme : que des fichiers texte .py/.txt aux noms sûrs, aucune bibliothèque native (.dll, .so, .exe),
     chaque fichier doit avoir l'empreinte annoncée, aucune extension ne peut remplacer une fonction de MiniLab.
  3. Analyse du code avant installation : code d'interface (glue.py) très restreint ; bibliothèques refusées si elles
     lancent un programme, ouvrent une connexion, chargent du code natif ou cachent du code à l'import.
  4. Exécution dans un PROCESSUS SÉPARÉ, sans aucun secret de MiniLab, avec un crochet d'audit : toute tentative de
     lancer un programme, d'ouvrir une connexion, de lire un fichier de l'utilisateur ou d'écrire hors du dossier
     de travail temporaire arrête le processus aussitôt.
  5. Les échanges ne contiennent que des données (arbres JSON validés), jamais du code ; en cas d'alerte l'extension
     est mise en QUARANTAINE avec un message clair, et chaque événement est inscrit dans le journal de sécurité.
Limite assumée : aucun contrôle écrit en Python ne vaut une isolation du système d'exploitation ; la signature
reste la défense principale et ces barrières limitent les dégâts si elle était un jour contournée.
"""
import ast
import hashlib
import io
import json
import math
import os
import re
import stat
import sys
import threading
import time
import zipfile

from . import donnees, signature, maj
from .analyse import MError

FORMAT = 1
ID = re.compile(r"[a-z][a-z0-9]{1,23}")
MAX_ARCHIVE = 40_000_000            # taille de l'archive
MAX_FICHIERS = 3000
MAX_FICHIER = 2_000_000             # taille réelle d'un fichier
MAX_TOTAL = 40_000_000              # taille réelle de l'ensemble
DELAI_APPEL = 25                    # secondes avant d'arrêter un calcul
DELAI_DEMARRAGE = 90
INACTIVITE = 180                    # le processus s'éteint s'il ne sert plus
REVOQUEES = set()                   # empreintes d'archives retirées par l'auteur (mises à jour de MiniLab)

# Extensions officielles connues du code : permet de proposer l'installation quand une de leurs fonctions est appelée.
CONNUES = {
    "symbolique": {
        "titre": "Calcul symbolique",
        "description": "Dérivées, intégrales, équations et simplifications exactes (syms, diff, int, solve, taylor, laplace, ilaplace, symsum, partfrac, simplify…).",
        "fonctions": ["syms", "sym", "int", "solve", "simplify", "expand", "subs", "limit",
                      "taylor", "laplace", "ilaplace", "symsum", "partfrac", "collect", "vpasolve"],
        "surcharges": ["diff", "factor", "double", "sin", "cos", "tan", "asin", "acos", "atan", "sinh", "cosh", "tanh", "exp", "log", "sqrt", "abs"],
        "taille_mo": 4,
        "fichier": "extensions/symbolique.json",
    },
}

PERMISSIONS = ("reseau", "fichiers", "processus")
REPERTOIRES_NOMS = re.compile(r"(extension\.json|glue\.py|LICENCES/[A-Za-z0-9_. \-]{1,80}|lib/[A-Za-z0-9_\-./]{1,180}\.(py|txt|md))")
NOMS_INTERDITS = {"sitecustomize.py", "usercustomize.py", "__main__.py", "conftest.py"}
MODULES_RESERVES = set(getattr(sys, "stdlib_module_names", ())) | {"numpy", "scipy", "matplotlib", "minilab", "pip", "setuptools"}


class Bloquee(Exception):
    """Une barrière de sécurité a arrêté l'extension ; le message est destiné à l'utilisateur."""


# ---------------------------------------------------------------- état, journal
def dossier():
    return os.path.join(donnees.folder(), "extensions")


def _etat():
    e = donnees.load("extensions.json", {})
    return e if isinstance(e, dict) else {}


def _sauver(etat):
    donnees.save("extensions.json", etat)


def journal(ext, evenement, detail=""):
    """Journal de sécurité, local, 300 lignes au plus : ce qui a été installé, refusé ou bloqué."""
    path = os.path.join(donnees.folder(), "securite.log")
    ligne = json.dumps({"t": time.strftime("%Y-%m-%d %H:%M:%S"), "ext": ext, "evt": evenement, "detail": str(detail)[:400]}, ensure_ascii=False)
    try:
        old = open(path, encoding="utf-8").read().splitlines() if os.path.isfile(path) else []
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(old[-299:] + [ligne]) + "\n")
    except OSError:
        pass


def lire_journal():
    try:
        return [json.loads(x) for x in open(os.path.join(donnees.folder(), "securite.log"), encoding="utf-8").read().splitlines()[-100:]]
    except (OSError, ValueError):
        return []


def installee(ext_id):
    """(version, dossier) de l'extension prête à servir, sinon None. Une extension en quarantaine ne sert pas."""
    e = _etat().get(ext_id)
    if not isinstance(e, dict) or e.get("quarantaine") or not e.get("actif", True):
        return None
    path = os.path.join(dossier(), ext_id, str(e.get("version")))
    return (e["version"], path) if os.path.isfile(os.path.join(path, "extension.json")) else None


def liste():
    """Ce que montrent les Paramètres : les extensions officielles, installées ou non."""
    etat, rows = _etat(), []
    for ext_id, c in CONNUES.items():
        e = etat.get(ext_id) if isinstance(etat.get(ext_id), dict) else {}
        rows.append({"id": ext_id, "titre": c["titre"], "description": c["description"], "taille_mo": c["taille_mo"],
                     "version": e.get("version"), "actif": bool(e.get("actif", True)), "quarantaine": e.get("quarantaine"),
                     "fonctions": c["fonctions"] + c["surcharges"][:3]})
    return rows


def noms_connus():
    return {f for c in CONNUES.values() for f in c["fonctions"]}


def fournisseur(nom):
    """Identifiant de l'extension installée qui fournit cette nouvelle fonction, sinon None."""
    for ext_id, c in CONNUES.items():
        if nom in c["fonctions"] and installee(ext_id):
            return ext_id
    return None


def manquante(nom):
    """Extension officielle (non installée ou en quarantaine) à qui appartient cette fonction, sinon None."""
    for ext_id, c in CONNUES.items():
        if nom in c["fonctions"] and not installee(ext_id):
            return ext_id
    return None


def surcharge(nom, ext_id="symbolique"):
    return nom in CONNUES[ext_id]["surcharges"] and installee(ext_id) is not None


def proposition(ext_id):
    c = CONNUES[ext_id]
    e = _etat().get(ext_id) if isinstance(_etat().get(ext_id), dict) else {}
    return {"id": ext_id, "titre": c["titre"], "taille_mo": c["taille_mo"], "quarantaine": e.get("quarantaine"),
            "installee": e.get("version")}


def erreur_manquante(nom, ext_id):
    c = CONNUES[ext_id]
    q = (_etat().get(ext_id) or {}).get("quarantaine")
    if q:
        msg = f"« {nom} » fait partie de l'extension « {c['titre']} », mise en quarantaine pour sécurité : {q.get('raison', '')}"
    else:
        msg = f"« {nom} » fait partie de l'extension « {c['titre']} », qui n'est pas installée (≈ {c['taille_mo']} Mo)."
    err = MError(msg)
    err.ext = proposition(ext_id)
    return err


# ---------------------------------------------------------------- barrière 3 : analyse du code
HARD_IMPORTS = {"socket", "ssl", "urllib.request", "http.client", "http.server", "ftplib", "smtplib", "telnetlib", "xmlrpc",
                "requests", "webbrowser", "winreg", "_winapi", "multiprocessing", "pickle", "marshal", "shelve", "pty",
                "ctypes", "_ctypes", "cffi", "subprocess", "_posixsubprocess", "asyncio", "imp", "pip", "setuptools"}
APPELS_DANGEREUX = {("os", n) for n in ("system", "popen", "remove", "unlink", "rmdir", "rename", "execv", "execvp", "execl", "spawnv",
                                         "fork", "startfile", "kill", "chmod", "symlink")} | \
                   {("shutil", n) for n in ("rmtree", "move", "copy", "copyfile", "copytree")} | \
                   {("subprocess", n) for n in ("Popen", "run", "call", "check_call", "check_output")} | \
                   {("socket", "socket"), ("webbrowser", "open")}
# Tolérances : fichiers d'origine vérifiée (SymPy 1.14.0, mpmath 1.3.0), reconnus à leur empreinte exacte ; seules les
# règles listées sont tolérées dans ce fichier (le code concerné est dans des fonctions jamais appelées par MiniLab, et le
# processus isolé bloque de toute façon ces actions). Un fichier modifié d'un seul octet perd sa tolérance.
TOLERANCES = {
    "mpmath/function_docs.py": ("8383cff27e882d798770bc80e74b312ba4e6a7f678fe944dfb00c4ad4f03d62e", {"texte codé très long (code caché ?)"}),
    "sympy/polys/monomials.py": ("e9c0c24d534d3c379e7b96edd114271ae627b0efdf79f8a81c0e661032874ae0", {"exec() sur du texte calculé à l'import"}),
    "sympy/printing/preview.py": ("dca69c80711c87728a25978a73b92f0fe2f8a5f7ed23c1a6eb67f1f7e562a5a9",
                                  {"import subprocess", "appel de subprocess.call", "appel de os.startfile", "appel de shutil.copyfile", "appel de shutil.move"}),
    "sympy/external/gmpy.py": ("f3dbd7735283e53890093c252fef7caf4d4a76ab0eb09a7373c5cdd51ed3c0ce", {"import ctypes"}),
    "sympy/printing/gtk.py": ("a6d9f063126be68c772c6e130836d1220c6c0a291a56f1335816aa2292135177", {"import subprocess", "appel de subprocess.check_call"}),
    "sympy/utilities/codegen.py": ("d627854a5c4681df6eb4c48fccde4dada4dfa124b395433d57f06719832e31cf", {"open() sur du texte calculé à l'import"}),
}
AUTORISES_GLUE = {"sympy", "mpmath", "math", "re", "fractions", "json", "functools", "itertools", "collections", "operator"}
ATTRIBUTS_INTERDITS = {"f_globals", "f_locals", "f_back", "f_builtins", "gi_frame", "cr_frame", "tb_frame", "mro", "func_globals"}
NOMS_INTERDITS_GLUE = {"eval", "exec", "compile", "__import__", "open", "input", "breakpoint", "globals", "locals", "vars",
                       "getattr", "setattr", "delattr", "__builtins__", "memoryview"}


def _entropie(s):
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in (s.count(x) for x in set(s)))


def analyser_glue(nom, source, modules=()):
    """Le code d'interface est le seul à parler à MiniLab : liste blanche très courte, aucun accès aux entrailles de Python."""
    problemes = []
    try:
        arbre = ast.parse(source)
    except (SyntaxError, ValueError) as e:
        return [f"{nom} : code illisible ({e})"]
    for n in ast.walk(arbre):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for m in ([a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""]):
                if isinstance(n, ast.ImportFrom) and n.level:
                    problemes.append(f"{nom} ligne {n.lineno} : import relatif interdit")
                elif m.split(".")[0] not in AUTORISES_GLUE and m.split(".")[0] not in modules:
                    problemes.append(f"{nom} ligne {n.lineno} : import de « {m} » non autorisé")
        elif isinstance(n, ast.Name) and (n.id in NOMS_INTERDITS_GLUE or (n.id.startswith("__") and n.id.endswith("__") and n.id != "__name__")):
            problemes.append(f"{nom} ligne {n.lineno} : usage de « {n.id} » interdit")
        elif isinstance(n, ast.Attribute) and (n.attr in ATTRIBUTS_INTERDITS or (n.attr.startswith("__") and n.attr.endswith("__"))):
            problemes.append(f"{nom} ligne {n.lineno} : accès à « {n.attr} » interdit")
    return problemes


def analyser_lib(chemin, source):
    """Bibliothèque embarquée : refus si elle peut agir hors de ses calculs (programme, réseau, code natif, code caché)."""
    try:
        arbre = ast.parse(source)
    except (SyntaxError, ValueError) as e:
        return [f"{chemin} : code illisible ({e})"]
    problemes = []

    empreinte = hashlib.sha256(source.encode("utf-8")).hexdigest()

    def refuse(regle, ligne):
        for fin, (sha, regles) in TOLERANCES.items():
            if chemin.endswith("/" + fin) and empreinte == sha and regle in regles:
                return
        problemes.append(f"{chemin} ligne {ligne} : {regle}")

    def import_time(corps):                       # instructions exécutées dès l'import (hors corps de fonction)
        for st in corps:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                continue
            yield st
            for champ in ("body", "orelse", "finalbody", "handlers"):
                sous = getattr(st, champ, None)
                if isinstance(sous, list):
                    for x in import_time([y for y in sous if isinstance(y, ast.stmt)] + [h for y in sous if isinstance(y, ast.ExceptHandler) for h in y.body]):
                        yield x

    for n in ast.walk(arbre):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for m in ([a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""]):
                if m in HARD_IMPORTS or m.split(".")[0] in HARD_IMPORTS:
                    refuse(f"import {m}", n.lineno)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) > 3000 and _entropie(n.value) > 5.3:
            refuse("texte codé très long (code caché ?)", n.lineno)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) \
                and (n.func.value.id, n.func.attr) in APPELS_DANGEREUX:
            refuse(f"appel de {n.func.value.id}.{n.func.attr}", n.lineno)
    for st in import_time(arbre.body):            # code qui s'exécute rien qu'en important la bibliothèque
        for n in ast.walk(st):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("eval", "exec", "compile", "__import__", "open") \
                    and n.args and not isinstance(n.args[0], ast.Constant):
                refuse(f"{n.func.id}() sur du texte calculé à l'import", n.lineno)
    return problemes


# ---------------------------------------------------------------- barrière 1 et 2 : archive
def _nom_sur(nom):
    if not REPERTOIRES_NOMS.fullmatch(nom) or ".." in nom or nom.startswith("/") or "//" in nom:
        return False
    parts = nom.split("/")
    return not any(p.startswith(".") or p in NOMS_INTERDITS or p.lower() in NOMS_INTERDITS for p in parts)


def valider(data, ext_id=None):
    """Contrôle l'archive d'une extension. Renvoie (description, {chemin: octets}) ou lève Bloquee avec la raison."""
    if len(data) > MAX_ARCHIVE:
        raise Bloquee("Archive trop volumineuse.")
    if hashlib.sha256(data).hexdigest() in REVOQUEES:
        raise Bloquee("Cette extension a été retirée par l'auteur de MiniLab (version dangereuse ou défectueuse).")
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise Bloquee("Ce fichier n'est pas une extension MiniLab (archive illisible).")
    infos = [i for i in z.infolist() if not i.is_dir()]
    if len(infos) > MAX_FICHIERS or len(infos) < 3:
        raise Bloquee("Nombre de fichiers anormal.")
    vus, fichiers, total = set(), {}, 0
    for i in infos:
        nom = i.filename
        if not _nom_sur(nom):
            raise Bloquee(f"Fichier refusé : « {nom[:80]} ». Une extension ne peut contenir que des fichiers texte .py/.txt aux noms simples.")
        if nom.lower() in vus:
            raise Bloquee(f"Fichier en double : « {nom} ».")
        vus.add(nom.lower())
        mode = (i.external_attr >> 16) & 0xFFFF
        if mode and (stat.S_ISLNK(mode) or stat.S_ISCHR(mode) or stat.S_ISBLK(mode) or stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode)):
            raise Bloquee(f"Lien ou fichier spécial refusé : « {nom} ».")
        if i.flag_bits & 0x1:
            raise Bloquee("Archive chiffrée refusée.")
        with z.open(i) as f:                        # on mesure ce qui sort réellement, pas ce que l'en-tête annonce
            contenu = f.read(MAX_FICHIER + 1)
        if len(contenu) > MAX_FICHIER:
            raise Bloquee(f"« {nom} » est anormalement gros.")
        total += len(contenu)
        if total > MAX_TOTAL:
            raise Bloquee("Contenu décompressé trop volumineux (archive piégée ?).")
        fichiers[nom] = contenu
    try:
        meta = json.loads(fichiers["extension.json"].decode("utf-8"))
        if not isinstance(meta, dict):
            raise ValueError
    except (KeyError, ValueError):
        raise Bloquee("Description de l'extension absente ou illisible.")
    cles = {"format", "id", "version", "titre", "description", "licence", "modules", "fonctions", "surcharges", "permissions", "fichiers", "minilab_min"}
    if set(meta) != cles or meta["format"] != FORMAT:
        raise Bloquee("Description de l'extension non conforme (format inconnu).")
    ident = meta["id"]
    if not isinstance(ident, str) or not ID.fullmatch(ident) or (ext_id and ident != ext_id):
        raise Bloquee("Identifiant de l'extension invalide ou différent de celui demandé.")
    try:
        maj.version_tuple(meta["version"])
        maj.version_tuple(meta["minilab_min"])
    except ValueError:
        raise Bloquee("Numéro de version invalide.")
    if maj.version_tuple(meta["minilab_min"]) > maj.version_tuple(maj.current()):
        raise Bloquee(f"Cette extension demande MiniLab {meta['minilab_min']} ou plus récent : mettez MiniLab à jour d'abord.")
    perms = meta["permissions"]
    if not isinstance(perms, dict) or set(perms) != set(PERMISSIONS) or any(v is not False for v in perms.values()):
        raise Bloquee("Cette extension demande des permissions (Internet, fichiers ou programmes) que MiniLab n'accorde pas.")
    mods = meta["modules"]
    if not (isinstance(mods, list) and mods and all(isinstance(m, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,40}", m) and m not in MODULES_RESERVES for m in mods)):
        raise Bloquee("Liste de modules invalide (un module ne peut pas porter le nom d'un module de Python ou de MiniLab).")
    from .fonctions import BUILTINS
    for cle, regle in (("fonctions", lambda n: n not in BUILTINS), ("surcharges", lambda n: True)):
        noms = meta[cle]
        if not (isinstance(noms, list) and all(isinstance(n, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,30}", n) for n in noms)):
            raise Bloquee(f"Liste « {cle} » invalide.")
        if not all(regle(n) for n in noms):
            raise Bloquee("Cette extension tente de remplacer une fonction de MiniLab : refusée.")
    if ident in CONNUES and not (set(meta["fonctions"]) <= set(CONNUES[ident]["fonctions"]) and set(meta["surcharges"]) <= set(CONNUES[ident]["surcharges"])):
        raise Bloquee("Cette extension déclare des fonctions que MiniLab ne lui connaît pas : refusée.")
    liste = meta["fichiers"]
    attendus = set(fichiers) - {"extension.json"}
    if not isinstance(liste, dict) or set(liste) != attendus:
        raise Bloquee("La liste des fichiers ne correspond pas au contenu de l'archive.")
    for nom, empreinte in liste.items():
        if hashlib.sha256(fichiers[nom]).hexdigest() != empreinte:
            raise Bloquee(f"Empreinte incorrecte pour « {nom} » : fichier modifié.")
    if "glue.py" not in fichiers:
        raise Bloquee("Fichier d'interface (glue.py) absent.")
    for nom in fichiers:
        if nom.startswith("lib/") and nom.split("/")[1].removesuffix(".py") not in mods:
            raise Bloquee(f"« {nom} » n'appartient à aucun module déclaré.")
    problemes = []
    for nom, contenu in fichiers.items():
        if nom.endswith(".py"):
            try:
                texte = contenu.decode("utf-8")
            except UnicodeDecodeError:
                raise Bloquee(f"« {nom} » n'est pas du texte.")
            problemes += analyser_glue(nom, texte, mods) if nom == "glue.py" else analyser_lib(nom, texte)
    if problemes:
        raise Bloquee("Le code de cette extension est refusé :\n• " + "\n• ".join(problemes[:6]) + (f"\n• … ({len(problemes)} problèmes)" if len(problemes) > 6 else ""))
    return meta, fichiers


def verifier_signature(entree, ext_id):
    """La description de l'extension (version, adresse, empreinte) doit être signée par l'auteur de MiniLab."""
    for cle in ("version", "url", "sha256"):
        if not isinstance(entree.get(cle), str):
            raise Bloquee("Description de l'extension incomplète.")
    marque = "/releases/download/ext-" + ext_id
    if marque not in entree["url"] and not entree["url"].startswith("http://127.0.0.1:"):
        raise Bloquee("Adresse de l'extension inattendue : refusée.")
    if signature.enabled():
        sig = signature._hex(str(entree.get("signature", "")), 64)
        if not (sig and signature.verify(signature.signing_key(), signature.update_message(entree["version"], entree["url"], entree["sha256"]), sig)):
            raise Bloquee("Cette extension n'est pas signée par l'auteur de MiniLab : elle est refusée. Rien n'a été installé.")


PROGRESS = {"step": "", "done": 0, "total": 0, "notes": {}}
BUSY = threading.Lock()


def etape(nom, fait=0, total=0, note=None):
    PROGRESS.update(step=nom, done=fait, total=total)
    if note:
        PROGRESS["notes"][nom] = note


def installer(data, ext_id=None, entree=None):
    """Installe une archive déjà téléchargée : toutes les barrières passent, sinon rien n'est écrit."""
    etape("contenu")
    try:
        meta, fichiers = valider(data, ext_id)
        if entree is not None:
            if entree["sha256"].lower() != hashlib.sha256(data).hexdigest() or entree["version"] != meta["version"]:
                raise Bloquee("L'archive ne correspond pas à la description signée : refusée.")
        actuelle = _etat().get(meta["id"], {}).get("version") if isinstance(_etat().get(meta["id"]), dict) else None
        if actuelle and maj.version_tuple(meta["version"]) < maj.version_tuple(actuelle):
            raise Bloquee(f"Une version plus récente ({actuelle}) est déjà installée : retour en arrière refusé.")
    except Bloquee as e:
        journal(ext_id or "?", "refusée à l'installation", e)
        raise ValueError(str(e))
    etape("contenu", note=f"{len(fichiers)} fichiers conformes · aucune permission demandée · code analysé")
    etape("installation")
    cible = os.path.join(dossier(), meta["id"], meta["version"])
    temp = cible + ".tmp"
    import shutil
    shutil.rmtree(temp, ignore_errors=True)
    for nom, contenu in fichiers.items():
        p = os.path.join(temp, *nom.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(contenu)
    etape("preparation")
    try:                                            # compile une fois pour toutes : le moteur démarre en 2 s au lieu de 8
        try:                                  # simple accélération : absent de l'installation Windows 1.2.1
            import compileall
            compileall.compile_dir(os.path.join(temp, "lib"), quiet=2, force=True)
        except ImportError:
            pass
    except Exception:
        pass
    shutil.rmtree(cible, ignore_errors=True)
    os.replace(temp, cible)
    etat = _etat()
    etat[meta["id"]] = {"version": meta["version"], "actif": True, "quarantaine": None}
    _sauver(etat)
    arreter()
    journal(meta["id"], "installée", f"version {meta['version']}")
    etape("termine")
    return meta["id"]


def installer_en_ligne(ext_id, maj_url):
    if ext_id not in CONNUES:
        raise ValueError("Extension inconnue.")
    etape("recherche")
    PROGRESS["notes"] = {}
    adresse = maj_url.rsplit("/", 1)[0] + "/" + CONNUES[ext_id]["fichier"]
    entree = json.loads(maj.download(adresse).decode("utf-8-sig"))
    try:
        verifier_signature(entree, ext_id)
    except Bloquee as e:
        journal(ext_id, "refusée : signature", e)
        raise ValueError(str(e))
    url = entree["url"]
    if not maj.official_file(maj_url, url):
        journal(ext_id, "refusée : adresse", url)
        raise ValueError("Cette extension ne vient pas du dépôt officiel : elle est refusée.")
    etape("recherche", note="Adresse officielle vérifiée · signature de l'auteur valide")
    data = maj.download(url, "telechargement", limit=MAX_ARCHIVE)
    etape("empreinte")
    if hashlib.sha256(data).hexdigest() != entree["sha256"].lower():
        journal(ext_id, "refusée : empreinte", "")
        raise ValueError("Archive endommagée ou modifiée (empreinte incorrecte). Rien n'a été installé.")
    etape("empreinte", note="SHA-256 identique à celui signé")
    return installer(data, ext_id, entree)


def installer_fichier_signe(data, description):
    """Archive + description signée (celle du dépôt, copiée avec le fichier) : même contrôle qu'en ligne, sans Internet."""
    try:
        entree = json.loads(description.decode("utf-8-sig")) if isinstance(description, (bytes, bytearray)) else description
        ext_id = next(i for i in CONNUES if CONNUES[i]["fichier"].split("/")[-1] == str(entree.get("fichier", "")) or i == entree.get("id"))
        verifier_signature(entree, ext_id)
    except (Bloquee, ValueError, StopIteration, AttributeError) as e:
        journal("?", "refusée : fichier non signé", e)
        raise ValueError(str(e) if isinstance(e, Bloquee) else "Fichier de description signée invalide.")
    PROGRESS["notes"] = {}
    etape("empreinte")
    if hashlib.sha256(data).hexdigest() != entree["sha256"].lower():
        journal(ext_id, "refusée : empreinte", "")
        raise ValueError("L'archive ne correspond pas à la description signée : refusée.")
    return installer(data, ext_id, entree)


def exclusive(action, *args):
    if not BUSY.acquire(blocking=False):
        raise ValueError("Une installation d'extension est déjà en cours.")
    try:
        PROGRESS.update(step="", done=0, total=0, notes={})
        return action(*args)
    finally:
        BUSY.release()


def supprimer(ext_id):
    import shutil
    arreter()
    shutil.rmtree(os.path.join(dossier(), ext_id), ignore_errors=True)
    etat = _etat()
    etat.pop(ext_id, None)
    _sauver(etat)
    journal(ext_id, "supprimée")


def regler(ext_id, actif):
    """Désactiver, ou réactiver (ce qui lève la quarantaine : l'utilisateur a lu le message)."""
    etat = _etat()
    if not isinstance(etat.get(ext_id), dict):
        raise ValueError("Extension non installée.")
    etat[ext_id]["actif"] = bool(actif)
    if actif:
        etat[ext_id]["quarantaine"] = None
    _sauver(etat)
    arreter()
    journal(ext_id, "réactivée" if actif else "désactivée")


def quarantaine(ext_id, raison):
    etat = _etat()
    if isinstance(etat.get(ext_id), dict):
        etat[ext_id]["quarantaine"] = {"raison": raison, "date": time.strftime("%Y-%m-%d %H:%M")}
        _sauver(etat)
    journal(ext_id, "QUARANTAINE", raison)


# ---------------------------------------------------------------- arbres de données (seul langage échangé)
TAGS = {"s", "i", "q", "f", "c", "+", "*", "^", "fn", "=", "l"}
FONCTIONS_ARBRE = {"sin", "cos", "tan", "asin", "acos", "atan", "sinh", "cosh", "tanh", "exp", "log", "abs", "erf", "erfc", "heaviside", "dirac"}
CONSTANTES = {"pi", "E", "I", "oo"}
NOM_SYMBOLE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,30}")
ENTIER = re.compile(r"-?[0-9]{1,400}")
FLOTTANT = re.compile(r"-?[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]+)?|-?inf|nan")


def arbre_valide(t):
    """Vérifie qu'un arbre reçu du processus ne contient que des données connues (profondeur et taille bornées)."""
    return arbre_valide_rec(t, 0, [0])


def arbre_valide_rec(t, d, etat):
    etat[0] += 1
    if etat[0] > 20000 or d > 200 or not isinstance(t, list) or not t or t[0] not in TAGS:
        return False
    k = t[0]
    if k == "s":
        return len(t) == 2 and isinstance(t[1], str) and bool(NOM_SYMBOLE.fullmatch(t[1]))
    if k == "i":
        return len(t) == 2 and isinstance(t[1], str) and bool(ENTIER.fullmatch(t[1]))
    if k == "q":
        return len(t) == 3 and all(isinstance(x, str) and ENTIER.fullmatch(x) for x in t[1:]) and t[2] not in ("0", "-0")
    if k == "f":
        return len(t) == 2 and isinstance(t[1], str) and bool(FLOTTANT.fullmatch(t[1]))
    if k == "c":
        return len(t) == 2 and t[1] in CONSTANTES
    if k in ("+", "*", "l"):
        return len(t) == 2 and isinstance(t[1], list) and all(arbre_valide_rec(x, d + 1, etat) for x in t[1])
    if k in ("^", "="):
        return len(t) == 3 and all(arbre_valide_rec(x, d + 1, etat) for x in t[1:])
    if k == "fn":
        return (len(t) == 3 and t[1] in FONCTIONS_ARBRE and isinstance(t[2], list) and 1 <= len(t[2]) <= 2
                and all(arbre_valide_rec(x, d + 1, etat) for x in t[2]))
    return False


# ---------------------------------------------------------------- barrière 4 : le processus isolé
class Moteur:
    """Un processus par extension, lancé à la demande, éteint après INACTIVITE secondes."""

    def __init__(self, ext_id):
        self.id, self.proc, self.verrou, self.dernier, self.tampon = ext_id, None, threading.RLock(), time.monotonic(), b""
        self.scratch = None

    def commande(self, dossier_ext):
        import tempfile
        self.scratch = tempfile.mkdtemp(prefix="minilab_ext_")
        code = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        base = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.join(code, "minilab.py")]
        env = {"MINILAB_EXT_WORKER": dossier_ext, "MINILAB_EXT_TMP": self.scratch, "PYINSTALLER_RESET_ENVIRONMENT": "1",
               "MINILAB_DATA": donnees.folder(), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
        for cle in ("SYSTEMROOT", "PATH", "LANG", "LD_LIBRARY_PATH"):
            if cle in os.environ:
                env[cle] = os.environ[cle]
        env.update(TEMP=self.scratch, TMP=self.scratch, TMPDIR=self.scratch)       # le seul endroit où l'extension peut écrire
        return base + ["--sans-fenetre"], env

    def demarrer(self):
        import subprocess
        pret = installee(self.id)
        if not pret:
            raise MError("Cette extension n'est pas disponible (non installée, désactivée ou en quarantaine).")
        cmd, env = self.commande(pret[1])
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env,
                                     cwd=self.scratch, creationflags=flags, close_fds=True)
        self.tampon = b""
        reponse = self._lire(DELAI_DEMARRAGE)
        if not reponse.get("pret"):
            self.arreter()
            raise MError("Le moteur de l'extension n'a pas démarré.")

    def _lire(self, delai):
        """Une ligne JSON du processus, avec délai (lecture dans un fil : portable, sans bloquer MiniLab)."""
        resultat = []

        def lire():
            try:
                resultat.append(self.proc.stdout.readline(4_000_000))
            except (OSError, ValueError):
                resultat.append(b"")
        fil = threading.Thread(target=lire, daemon=True)
        fil.start()
        fil.join(delai)
        if fil.is_alive():
            self.arreter()
            raise MError(f"Calcul trop long (plus de {delai} s) : interrompu.")
        ligne = resultat[0] if resultat else b""
        if not ligne:
            self.arreter()
            raise MError("Le moteur de l'extension s'est arrêté sans réponse.")
        try:
            r = json.loads(ligne.decode("utf-8"))
        except ValueError:
            self.arreter()
            raise MError("Réponse illisible du moteur de l'extension : refusée.")
        if isinstance(r, dict) and "bloque" in r:
            raison = str(r["bloque"])[:300]
            self.arreter()
            quarantaine(self.id, raison)
            raise Bloquee(raison)
        return r if isinstance(r, dict) else {}

    def appeler(self, requete):
        with self.verrou:
            if self.proc is None or self.proc.poll() is not None:
                self.demarrer()
            self.dernier = time.monotonic()
            try:
                self.proc.stdin.write((json.dumps(requete) + "\n").encode("utf-8"))
                self.proc.stdin.flush()
            except (OSError, ValueError):
                self.arreter()
                raise MError("Le moteur de l'extension ne répond plus : réessayez.")
            try:
                r = self._lire(DELAI_APPEL)
            except Bloquee as e:
                raise MError(message_blocage(self.id, str(e)))
            self.dernier = time.monotonic()
            if "erreur" in r:
                raise MError(str(r["erreur"])[:500])
            return r

    def arreter(self):
        p, self.proc = self.proc, None
        if p is not None:
            try:
                p.kill()
                p.wait(5)
            except Exception:
                pass
        if self.scratch:
            import shutil
            shutil.rmtree(self.scratch, ignore_errors=True)
            self.scratch = None


MOTEURS = {}


def moteur(ext_id):
    return MOTEURS.setdefault(ext_id, Moteur(ext_id))


def arreter():
    for m in MOTEURS.values():
        m.arreter()


def _veilleur():
    while True:
        time.sleep(30)
        for m in list(MOTEURS.values()):
            if m.proc is not None and time.monotonic() - m.dernier > INACTIVITE and m.verrou.acquire(blocking=False):
                try:
                    m.arreter()
                finally:
                    m.verrou.release()


threading.Thread(target=_veilleur, daemon=True).start()


def message_blocage(ext_id, raison):
    titre = CONNUES.get(ext_id, {}).get("titre", ext_id)
    return (f"MiniLab a arrêté l'extension « {titre} » par sécurité : {raison} "
            "L'extension est en quarantaine ; vos fichiers n'ont pas été touchés. Détails dans Paramètres > Extensions.")


# ---------------------------------------------------------------- utilisation depuis l'interpréteur
def arbre_de(v):
    """Valeur MiniLab → arbre de données (nombres réels seulement)."""
    import numpy as np
    from .valeurs import Sym, numeric, Char
    if isinstance(v, Sym):
        return v.t
    if isinstance(v, Char):
        raise MError("Le texte n'est pas accepté ici : utilisez des variables symboliques (syms x).")
    a = numeric(v)
    if a.size != 1 or np.iscomplexobj(a) and a.imag.flat[0] != 0:
        raise MError("Les expressions symboliques ne prennent pour l'instant que des nombres seuls (pas de matrices).")
    x = float(a.real.flat[0])
    if x != x or x in (float("inf"), float("-inf")):
        return ["f", "nan" if x != x else ("inf" if x > 0 else "-inf")]
    return ["i", str(int(x))] if x == int(x) and abs(x) < 1e15 else ["f", repr(x)]


def valeur_de(r):
    """Réponse du processus → valeur MiniLab (Sym), après validation stricte."""
    from .valeurs import Sym
    t, s = r.get("t"), r.get("s")
    if not arbre_valide(t) or not isinstance(s, str) or len(s) > 20000 or not s.isprintable():
        raise MError("Réponse invalide de l'extension : refusée.")
    return Sym(t, s)


def _erreur(msg):
    raise MError(msg)


def appeler(it, ext_id, fonction, valeurs, nargout=1):
    """Exécute une fonction de l'extension dans son processus isolé."""
    if getattr(it, "exam", False):
        raise MError("Les extensions sont désactivées en mode examen.")
    if not installee(ext_id):
        raise erreur_manquante(fonction, ext_id)
    from .valeurs import Char, Sym, text_of
    if fonction in ("syms", "sym") and valeurs and all(isinstance(v, Char) for v in valeurs):
        noms = [text_of(v) for v in valeurs]
        for n in noms:
            if n in ("real", "positive", "integer", "rational", "clear"):
                raise MError(f"syms : l'option « {n} » n'est pas encore prise en charge (une hypothèse ignorée donnerait des résultats faux).")
            if not NOM_SYMBOLE.fullmatch(n) or n in it.builtins:
                raise MError(f"syms : « {n} » n'est pas un nom de variable valide (lettres, chiffres et _ ; pas le nom d'une fonction).")
        if fonction == "sym":
            return Sym(["s", noms[0]], noms[0]) if len(noms) == 1 else _erreur("sym : un seul nom à la fois.")
        for n in noms:
            it.store(n, Sym(["s", n], n))
        return None
    r = moteur(ext_id).appeler({"fn": fonction, "args": [arbre_de(v) for v in valeurs]})
    if "nombre" in r:
        import numpy as np
        from .valeurs import num
        x = r["nombre"]
        if not isinstance(x, (int, float)) or isinstance(x, bool):
            raise MError("Réponse invalide de l'extension : refusée.")
        return num(np.array(float(x)))
    return valeur_de(r)


def operation(op, x, y=None):
    """Opérateurs (+ - * / ^ ==) sur des expressions symboliques."""
    from .valeurs import Sym
    ext = "symbolique"
    table = {"+": "+", "-": "-", "*": "*", ".*": "*", "/": "/", "./": "/", "^": "^", ".^": "^", "==": "==", "neg": "neg"}
    if op not in table:
        raise MError(f"L'opérateur « {op} » n'est pas disponible sur des expressions symboliques.")
    it = type("It", (), {"exam": False})()
    return appeler(it, ext, "op" + table[op], [x] if y is None else [x, y])


# ---------------------------------------------------------------- processus isolé : côté « travailleur »
def _chemins_lecture(dossier_ext):
    import sysconfig
    racines = {dossier_ext, sys.prefix, sys.base_prefix, sys.exec_prefix, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}
    racines |= {v for v in sysconfig.get_paths().values() if v}
    if getattr(sys, "_MEIPASS", None):
        racines.add(sys._MEIPASS)
    for var in ("WINDIR", "SystemRoot"):
        if os.environ.get(var):
            racines.add(os.environ[var])
    if os.name != "nt":
        racines |= {"/usr/lib", "/lib", "/usr/local/lib", "/usr/share/zoneinfo", "/etc/localtime", "/proc/self"}
    return [os.path.normcase(os.path.realpath(r)) for r in racines if r]


def _installer_garde(dossier_ext, scratch, sortie):
    """Crochet d'audit : à la première infraction, rapport à MiniLab puis arrêt immédiat du processus (impossible à rattraper)."""
    lecture = _chemins_lecture(dossier_ext)
    ecriture = [os.path.normcase(os.path.realpath(scratch))]

    def sous(p, racines):
        return any(p == r or p.startswith(r.rstrip("\\/") + os.sep) for r in racines)

    def norm(p):
        if isinstance(p, int):
            return None
        if isinstance(p, bytes):
            p = os.fsdecode(p)
        return os.path.normcase(os.path.realpath(os.path.abspath(str(p))))

    def stop(raison):
        try:
            os.write(sortie, (json.dumps({"bloque": raison}) + "\n").encode("utf-8"))
        finally:
            os._exit(86)

    ECRITURE = {"os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.chmod", "os.truncate", "os.symlink", "os.link", "os.utime",
                "os.chown", "os.mkfifo", "os.mknod", "shutil.copyfile", "shutil.rmtree", "shutil.move", "shutil.copytree",
                "shutil.unpack_archive", "shutil.chown", "os.setxattr", "os.removexattr"}
    LISTAGE = {"os.listdir", "os.scandir", "glob.glob"}
    PROCESSUS = {"subprocess.Popen": "lancer un programme", "os.system": "lancer un programme", "os.exec": "lancer un programme",
                 "os.posix_spawn": "lancer un programme", "os.spawn": "lancer un programme", "os.fork": "créer un processus",
                 "os.forkpty": "créer un processus", "os.startfile": "ouvrir un fichier ou un programme", "os.kill": "arrêter un processus",
                 "os.killpg": "arrêter un processus", "os.putenv": "modifier l'environnement", "os.unsetenv": "modifier l'environnement"}
    IMPORTS = {"cffi", "_cffi_backend", "winreg", "_winapi", "_posixsubprocess", "_overlapped", "multiprocessing"}

    def hook(event, args):
        try:
            if event == "open":
                chemin, mode, flags = args
                p = norm(chemin)
                if p is None:
                    return
                ecrit = (isinstance(mode, str) and any(c in mode for c in "wax+")) or \
                        (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC))
                if ecrit and not sous(p, ecriture):
                    stop(f"elle a voulu écrire dans « {os.path.basename(p)[:40]} », hors de son dossier de travail temporaire.")
                if not ecrit and not sous(p, lecture + ecriture):
                    stop(f"elle a voulu lire un fichier de votre ordinateur (« {os.path.basename(p)[:40]} »).")
            elif event in ECRITURE:
                for a in args:
                    if isinstance(a, (str, bytes)) and not sous(norm(a), ecriture):
                        stop(f"elle a voulu modifier un fichier hors de son dossier de travail ({event.split('.')[-1]}).")
            elif event in LISTAGE:
                a = args[0] if args else None
                if isinstance(a, (str, bytes)) and not sous(norm(a), lecture + ecriture):
                    stop("elle a voulu parcourir un dossier de votre ordinateur.")
            elif event in PROCESSUS:
                stop(f"elle a voulu {PROCESSUS[event]}.")
            elif event.startswith("socket."):
                if event not in ("socket.__new__", "socket.close"):
                    stop("elle a voulu se connecter à Internet ou au réseau local.")
                elif event == "socket.__new__":
                    stop("elle a voulu ouvrir une connexion réseau.")
            elif event.startswith("ctypes.") and event not in ("ctypes.create_string_buffer", "ctypes.create_unicode_buffer"):
                stop(f"elle a voulu charger du code natif ou toucher à la mémoire ({event}).")
            elif event == "import" and args and (args[0] in IMPORTS or str(args[0]).split(".")[0] in IMPORTS):
                stop(f"elle a voulu utiliser le module système « {args[0]} ».")
        except SystemExit:
            raise
        except BaseException:                         # un contrôle qui échoue ne doit jamais laisser passer
            stop("un contrôle de sécurité a échoué par précaution.")

    for nom in list(sys.modules):                     # modules qui donneraient un accès direct, sans événement d'audit
        if nom.split(".")[0] in IMPORTS:
            sys.modules[nom] = None
    sp = sys.modules.get("subprocess")                # Popen reste importable (bloqué par son événement) mais sans moteur dessous
    for attr in ("_posixsubprocess", "_fork_exec", "_winapi"):
        if sp is not None and hasattr(sp, attr):
            setattr(sp, attr, None)
    try:                                              # importer ctypes ouvre la bibliothèque de Python : à faire avant la surveillance
        import ctypes  # noqa: F401
    except ImportError:
        pass
    sys.addaudithook(hook)
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (2_500_000_000, 2_500_000_000))
        resource.setrlimit(resource.RLIMIT_CPU, (300, 300))
    except Exception:
        pass


def worker_main():
    """Point d'entrée du processus isolé (appelé tout au début de minilab.serveur, jamais dans l'application normale)."""
    dossier_ext = os.environ["MINILAB_EXT_WORKER"]
    scratch = os.environ["MINILAB_EXT_TMP"]
    for cle in list(os.environ):                      # aucun secret hérité
        if cle not in ("MINILAB_EXT_WORKER", "MINILAB_EXT_TMP", "SYSTEMROOT", "PATH", "TEMP", "TMP", "TMPDIR", "LANG", "MINILAB_DATA"):
            os.environ.pop(cle, None)

    def envoyer(obj):
        data = (json.dumps(obj) + "\n").encode("utf-8")
        while data:
            data = data[os.write(1, data):]

    try:
        meta = json.load(open(os.path.join(dossier_ext, "extension.json"), encoding="utf-8"))
        _installer_garde(dossier_ext, scratch, 1)
        sys.dont_write_bytecode = True
        sys.path.append(os.path.join(dossier_ext, "lib"))
        sys.path.append(dossier_ext)
        import glue
        envoyer({"pret": True, "id": meta["id"], "version": meta["version"]})
    except Exception as e:
        envoyer({"erreur": f"démarrage impossible : {type(e).__name__}"})
        os._exit(2)
    tampon = b""
    while True:
        while b"\n" not in tampon:
            bloc = os.read(0, 65536)
            if not bloc:
                os._exit(0)
            tampon += bloc
            if len(tampon) > 8_000_000:
                os._exit(3)
        ligne, tampon = tampon.split(b"\n", 1)
        try:
            requete = json.loads(ligne.decode("utf-8"))
            envoyer(glue.appeler(requete["fn"], requete["args"]))
        except Exception as e:
            envoyer({"erreur": str(e)[:400] if isinstance(e, ValueError) else f"erreur interne ({type(e).__name__}: {str(e)[:120]})"})
