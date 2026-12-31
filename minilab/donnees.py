"""Données personnelles (réglages, historique, brouillons) : uniquement sur cet ordinateur."""
import json
import os
import threading

LOCK = threading.RLock()
UPDATE_URL = "https://raw.githubusercontent.com/CoderNoo/MiniLab1.2.0/main/manifest.json"
MIRROR_URL = "https://minilab-opal.vercel.app/manifest.json"     # seconde voie, si GitHub ne répond plus


def folder():
    path = os.environ.get("MINILAB_DATA")
    if not path:
        if os.name == "nt" and os.environ.get("APPDATA"):
            path = os.path.join(os.environ["APPDATA"], "MiniLab")
        else:
            path = os.path.join(os.path.expanduser("~"), ".minilab")
    os.makedirs(path, exist_ok=True)
    return path


DEFAULTS = {"theme": "clair", "police": 14, "format": "short", "propositions": True,
            "historique": True, "maj_url": UPDATE_URL, "maj_auto": True, "dossier": "",
            "verification": True, "rouvrir": True, "variables": True, "schema": 2,
            "langue": "auto", "accueil": True, "visite": False, "ignore_maj": "", "fantome": False,
            "ouverture": "meme", "fenetre_lancement": "derniere", "limite_temps": 0, "examen": False, "economie_memoire": True, "rapports": "demander",
            "animations": True, "densite": "confortable", "tabulation": 4, "barre_etat": True, "ruban": True}     # fichier .m ouvert depuis l'Explorateur : meme | nouvelle | demander


def load(name, default):
    try:
        with open(os.path.join(folder(), name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(name, value):
    path = os.path.join(folder(), name)
    with LOCK:
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False)
        os.replace(path + ".tmp", path)


def remove(name):
    try:
        os.remove(os.path.join(folder(), name))
    except OSError:
        pass


def system_language():
    """Langue de l'interface du système : « fr » pour le français, « en » pour toute autre langue."""
    code = ""
    if os.name == "nt":
        try:
            import ctypes
            code = {0x0C: "fr"}.get(ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0xFF, "")
        except Exception:
            code = ""
    if not code:
        for var in ("LC_ALL", "LC_MESSAGES", "LANGUAGE", "LANG"):
            value = os.environ.get(var, "")
            if value and value not in ("C", "POSIX"):
                code = "fr" if value.lower().startswith("fr") else "en"
                break
    return code or "en"


def settings(changes=None):
    stored = load("reglages.json", {})
    if isinstance(stored, dict) and stored.get("schema", 1) < 3 and stored.get("langue") == "fr":
        stored = {k: v for k, v in stored.items() if k != "langue"}     # « fr » était la valeur par défaut, pas un choix
    if isinstance(stored, dict) and stored.get("schema", 1) < 2 and not stored.get("maj_url"):
        stored = {k: v for k, v in stored.items() if k not in ("maj_url", "schema")}   # adresse préremplie
    result = dict(DEFAULTS)
    for key, value in {**(stored if isinstance(stored, dict) else {}), **(changes or {})}.items():
        if key in DEFAULTS and type(value) is type(DEFAULTS[key]):
            result[key] = value
    result["schema"] = 3
    result["langue_effective"] = system_language() if result["langue"] == "auto" else result["langue"]
    if os.environ.get("MINILAB_FANTOME") == "1":
        result["fantome"] = True
    # source officielle imposée ; seul un serveur d'essai sur ce PC peut la remplacer
    test = os.environ.get("MINILAB_UPDATE_URL", "")
    result["maj_url"] = test if test.startswith("http://127.0.0.1:") else UPDATE_URL
    if result["ouverture"] not in ("meme", "nouvelle", "demander"):
        result["ouverture"] = "meme"
    if not 0 <= result["limite_temps"] <= 86400:
        result["limite_temps"] = 0
    if result["fenetre_lancement"] not in ("derniere", "maximisee", "standard"):
        result["fenetre_lancement"] = "derniere"
    result["police"] = min(24, max(11, result["police"]))
    if result["densite"] not in ("confortable", "compact"):
        result["densite"] = "confortable"
    if result["tabulation"] not in (2, 3, 4, 8):
        result["tabulation"] = 4
    if changes is not None:
        save("reglages.json", result)
    return result


def forget_history():
    """Efface les commandes partout : console de la séance et ancien historique de la version 1.0."""
    session = load("seance.json", None)
    if isinstance(session, dict) and session.get("console"):
        session["console"] = []
        save("seance.json", session)
    try:
        os.remove(os.path.join(os.path.expanduser("~"), ".minilab_historique.json"))
    except OSError:
        pass


def drop_obsolete():
    """Les anciens brouillons ne servent plus dès que la séance est enregistrée."""
    if isinstance(load("seance.json", None), dict):
        remove("brouillons.json")
        remove("onglets.json")


# ------------------------------------------------------------------ anciennes versions des fichiers .m
VERSIONS_PER_FILE = 10
VERSIONS_MAX_BYTES = 2_000_000


def _version_folder(path):
    import hashlib
    key = hashlib.sha256(os.path.normcase(os.path.abspath(path)).encode("utf-8")).hexdigest()[:16]
    return os.path.join(folder(), "versions", key)


def keep_version(path):
    """Avant d'écraser un fichier, garde son ancien contenu (10 versions par fichier au plus)."""
    try:
        if not os.path.isfile(path) or os.path.getsize(path) > VERSIONS_MAX_BYTES:
            return
        with open(path, "rb") as f:
            old = f.read()
        where = _version_folder(path)
        os.makedirs(where, exist_ok=True)
        existing = sorted(os.listdir(where))
        if existing:
            with open(os.path.join(where, existing[-1]), "rb") as f:
                if f.read() == old:
                    return                                  # identique à la dernière version gardée
        import time
        stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime())
        same = [int(n[16:19]) for n in existing if n.startswith(stamp + "-") and n[16:19].isdigit()]
        number = max(same) + 1 if same else 0                # toujours après les versions déjà gardées
        name = f"{stamp}-{number:03d}.m"
        with open(os.path.join(where, name), "wb") as f:
            f.write(old)
        for extra in sorted(os.listdir(where))[:-VERSIONS_PER_FILE]:
            os.remove(os.path.join(where, extra))
    except OSError:
        pass                                                # la sauvegarde de sécurité ne doit jamais empêcher d'enregistrer


def list_versions(path):
    where = _version_folder(path)
    try:
        names = sorted(os.listdir(where), reverse=True)
    except OSError:
        return []
    return [{"id": n, "size": os.path.getsize(os.path.join(where, n))} for n in names if n.endswith(".m")]


def read_version(path, version):
    import re
    if not re.fullmatch(r"\d{8}-\d{6}-\d{3}\.m", version):
        raise ValueError("Version inconnue.")
    with open(os.path.join(_version_folder(path), version), encoding="utf-8", errors="replace") as f:
        return f.read()
