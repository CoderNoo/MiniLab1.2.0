"""Données personnelles (réglages, historique, brouillons) : uniquement sur cet ordinateur."""
import json
import os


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
            "historique": True, "maj_url": "", "maj_auto": True, "dossier": "",
            "verification": True, "rouvrir": True}


def load(name, default):
    try:
        with open(os.path.join(folder(), name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(name, value):
    path = os.path.join(folder(), name)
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
    result = dict(DEFAULTS)
    for key, value in {**(stored if isinstance(stored, dict) else {}), **(changes or {})}.items():
        if key in DEFAULTS and type(value) is type(DEFAULTS[key]):
            result[key] = value
    result["police"] = min(24, max(11, result["police"]))
    if changes is not None:
        save("reglages.json", result)
    return result
