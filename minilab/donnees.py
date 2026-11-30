"""Données personnelles (réglages, historique, brouillons) : uniquement sur cet ordinateur."""
import json
import os
import threading

LOCK = threading.RLock()
UPDATE_URL = "https://raw.githubusercontent.com/CoderNoo/MiniLab1.2.0/main/manifest.json"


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
            "langue": "fr", "accueil": True, "visite": False, "ignore_maj": ""}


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


def settings(changes=None):
    stored = load("reglages.json", {})
    if isinstance(stored, dict) and stored.get("schema", 1) < 2 and not stored.get("maj_url"):
        stored = {k: v for k, v in stored.items() if k not in ("maj_url", "schema")}   # adresse préremplie
    result = dict(DEFAULTS)
    for key, value in {**(stored if isinstance(stored, dict) else {}), **(changes or {})}.items():
        if key in DEFAULTS and type(value) is type(DEFAULTS[key]):
            result[key] = value
    result["schema"] = 2
    # source officielle imposée ; seul un serveur d'essai sur ce PC peut la remplacer
    test = os.environ.get("MINILAB_UPDATE_URL", "")
    result["maj_url"] = test if test.startswith("http://127.0.0.1:") else UPDATE_URL
    result["police"] = min(24, max(11, result["police"]))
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
