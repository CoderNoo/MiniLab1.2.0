"""Retour automatique : une mise à jour qui ne démarre pas correctement est abandonnée.

Le lanceur ignore une version dont l'importation échoue et prend la précédente.  Une version
installée compte donc ses démarrages tant que la fenêtre n'a pas confirmé que tout fonctionne ;
après trois essais sans confirmation, elle refuse de se charger.
"""
import os

from . import donnees
from .maj import CODE, current

FILE = "garde.json"
MAX_TRIES = 3


def state():
    stored = donnees.load(FILE, {})
    return stored if isinstance(stored, dict) else {}


def is_update():
    """Vrai pour une version venue d'une mise à jour (la version d'origine ne se bloque jamais)."""
    def same(path):
        return os.path.normcase(os.path.realpath(path))
    return same(os.path.dirname(CODE)) == same(os.path.join(donnees.folder(), "maj"))


def start():
    if not is_update():
        return
    data, version = state(), current()
    entry = data.get(version, {})
    if entry.get("ok"):
        return
    if entry.get("tries", 0) >= MAX_TRIES:
        entry["failed"] = True
        data[version] = entry
        donnees.save(FILE, data)
        raise RuntimeError(f"MiniLab {version} n'a pas démarré correctement : retour à la version précédente.")
    data[version] = {"tries": entry.get("tries", 0) + 1}
    donnees.save(FILE, data)


def reject():
    """Version qui ne peut pas se charger : le lanceur passe tout de suite à la précédente."""
    if is_update():
        data = state()
        data[current()] = {"failed": True, "tries": MAX_TRIES}
        donnees.save(FILE, data)


def confirm():
    data = state()
    data[current()] = {"ok": True}
    donnees.save(FILE, data)


def forget(version):
    """Une réinstallation redonne sa chance à la version."""
    data = state()
    if data.pop(version, None) is not None:
        donnees.save(FILE, data)


def failed(version):
    return bool(state().get(version, {}).get("failed"))


def failed_newer():
    """Version plus récente abandonnée, à signaler à l'utilisateur."""
    from .maj import version_tuple
    found = [v for v, e in state().items()
             if e.get("failed") and version_tuple(v) > version_tuple(current())]
    return max(found, key=version_tuple) if found else ""
