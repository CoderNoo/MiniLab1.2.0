"""Dossiers où un programme .m n'a pas le droit d'écrire, de copier, de déplacer ni de supprimer :
le code de MiniLab, ses données (réglages, clés, séance) et les dossiers système. Un script reçu d'un tiers
ne peut ainsi ni saboter MiniLab (mises à jour, signature) ni abîmer le système."""
import os
from .valeurs import MError

_SYSTEME = ("/etc", "/usr", "/bin", "/sbin", "/boot", "/lib", "/lib64", "/sys", "/proc", "/dev", "/var/lib", "/opt")


def _norm(p):
    return os.path.normcase(os.path.realpath(os.path.abspath(p)))


def _dessous(path, base):
    base = _norm(base)
    return path == base or path.startswith(base.rstrip("\\/") + os.sep)


def zones():
    from . import donnees
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    z = [code, donnees.folder()]
    if os.name == "nt":
        for var in ("WINDIR", "SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData"):
            if os.environ.get(var):
                z.append(os.environ[var])
    else:
        z.extend(_SYSTEME)
    return z


def is_protected(path):
    p = _norm(path)
    return any(_dessous(p, z) for z in zones() if z)


def check_write(path):
    """Lève une erreur claire si le chemin est dans une zone protégée."""
    if is_protected(path):
        raise MError("Dossier protégé : MiniLab refuse de modifier ce dossier (programme MiniLab, réglages ou système). "
                     "Choisissez un dossier de travail, par exemple Documents.")
