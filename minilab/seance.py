"""Reprise de séance, « Quoi de neuf ? » et rapport d'erreur.  Tout reste sur l'ordinateur."""
import json
import os
import platform
import re
import time

import numpy as np

from . import donnees
from .maj import CODE
from .valeurs import Char, is_int, cast_int

ERRORS = []
MAX_ELEMENTS = 100_000


def note(text):
    ERRORS.append(time.strftime("%H:%M:%S ") + text.strip())
    del ERRORS[:-10]


INTEGERS = ("int8", "int16", "int32", "int64", "uint8", "uint16", "uint32", "uint64")


def save_variables(it):
    """Nombres, booléens et textes seulement, avec une limite de taille."""
    data, total, skipped = {}, 0, []
    for name, v in it.base.vars.items():
        a = v.a if isinstance(v, Char) else v
        if not isinstance(a, np.ndarray) or a.dtype == object or total + a.size > MAX_ELEMENTS:
            skipped.append(name)
            continue
        total += a.size
        kind = "char" if isinstance(v, Char) else "bool" if a.dtype == bool else \
            "complex" if np.iscomplexobj(a) else a.dtype.name if is_int(a) else "double"
        flat = a.flatten()
        values = [flat.real.tolist(), flat.imag.tolist()] if kind == "complex" else flat.tolist()
        data[name] = [kind, list(a.shape), values]
    donnees.save("variables.json", {"vars": data, "skipped": skipped})


def load_variables(it):
    stored = donnees.load("variables.json", {})
    for name, item in (stored.get("vars", {}) if isinstance(stored, dict) else {}).items():
        try:
            kind, shape, values = item
            if kind == "complex":
                a = np.array(values[0]) + 1j * np.array(values[1])
            else:
                a = np.array(values, dtype=bool if kind == "bool" else float)
            a = a.reshape(shape)
            if kind in INTEGERS:
                a = cast_int(a, np.dtype(kind))
            it.base.vars[name] = Char(a) if kind == "char" else a
        except (ValueError, TypeError):
            note(f"variable non restaurée : type inattendu")


def changes():
    try:
        with open(os.path.join(CODE, "version.json"), encoding="utf-8") as f:
            return json.load(f).get("changes", [])
    except (OSError, ValueError):
        return []


def news(version):
    """Nouveautés à montrer au premier démarrage d'une version."""
    return changes() if donnees.load("version_vue.json", None) != version else None


def report(version, window_errors):
    lines = [f"MiniLab {version}", f"{platform.system()} {platform.release()} — Python {platform.python_version()}",
             "", "Erreurs du moteur :"]
    lines += ERRORS or ["(aucune)"]
    lines += ["", "Erreurs de la fenêtre :"] + ([str(e)[:300] for e in window_errors][-10:] or ["(aucune)"])
    return anonymize("\n".join(lines))


def anonymize(text):
    """Retire chemins, noms, adresses, clés et textes cités (qui peuvent venir d'un script)."""
    def source(m):                              # fichiers de Python / MiniLab : le nom seul suffit au diagnostic
        return 'File "' + re.split(r"[\\/]", m[1])[-1] + '"' if m[1].endswith(".py") else 'File "<fichier>"'
    text = re.sub(r'File "([^"\n]*)"', source, text)
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "<adresse>", text)
    text = re.sub(r"«[^»\n]*»", "« … »", text)
    lines = []
    for line in text.split("\n"):
        if not line.startswith(('  File "', "    ")):
            line = re.sub(r"(?<!\w)'[^'\n]*'|\"[^\"\n]*\"", "'…'", line)
            # un chemin peut contenir des espaces : tout ce qui suit est retiré
            line = re.sub(r"(\b[A-Za-z]:[\\/]|\\\\|(?<![\w.])~?/(?=[\w.])).*", "<chemin>", line)
            line = re.sub(r"[^\s'\"]+\.(m|mat)\b", "<fichier>", line)
        lines.append(line)
    text = "\n".join(lines)
    text = re.sub(r"\b(?=[A-Za-z_-]*\d)[A-Za-z0-9_-]{24,}\b", "<clé>", text)
    user = os.path.basename(os.path.expanduser("~"))
    if len(user) > 2:
        text = re.sub(r"(?i)\b" + re.escape(user) + r"\b", "<utilisateur>", text)
    return text
