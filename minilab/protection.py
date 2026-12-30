"""Dossiers où un programme .m n'a pas le droit d'écrire, de copier, de déplacer ni de supprimer :
le code de MiniLab, ses données (réglages, clés, séance) et les dossiers système. Un script reçu d'un tiers
ne peut ainsi ni saboter MiniLab (mises à jour, signature) ni abîmer le système."""
import os
from .valeurs import MError
from . import confiance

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


# Emplacements qui exécutent quelque chose à l'ouverture de la session ou donnent accès à la machine : un script .m
# reçu d'autrui ne doit jamais pouvoir s'y installer.
_DEMARRAGE = (".bashrc", ".bash_profile", ".bash_login", ".bash_logout", ".bash_aliases", ".profile", ".zshrc", ".zshenv",
              ".zprofile", ".zlogin", ".xprofile", ".xsessionrc", ".ssh", ".config/autostart", ".config/systemd",
              ".config/fish", ".config/plasma-workspace", ".local/bin", ".local/share/applications", ".local/share/systemd",
              "Library/LaunchAgents")
_DEMARRAGE_WINDOWS = (r"Microsoft\Windows\Start Menu",)
_PROGRAMMES = (".bat", ".cmd", ".com", ".exe", ".scr", ".ps1", ".psm1", ".vbs", ".vbe", ".js", ".jse", ".wsf", ".hta",
               ".msi", ".reg", ".lnk", ".url", ".dll", ".jar", ".sh", ".desktop", ".command")


def demarrage():
    home = os.path.expanduser("~")
    z = [os.path.join(home, *p.split("/")) for p in _DEMARRAGE]
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        if appdata:
            z += [os.path.join(appdata, p) for p in _DEMARRAGE_WINDOWS]
        z += [os.path.join(home, d, p) for d in ("Documents", "OneDrive\\Documents") for p in ("PowerShell", "WindowsPowerShell")]
    return z


def is_protected(path):
    p = _norm(path)
    return any(_dessous(p, z) for z in zones() + demarrage() if z)


def check_write(path):
    """Lève une erreur claire si le chemin est dans une zone protégée."""
    if is_protected(path):
        raise MError("Dossier protégé : MiniLab refuse de modifier ce dossier (programme MiniLab, réglages ou système). "
                     "Choisissez un dossier de travail, par exemple Documents.")
    # Windows ignore les points et espaces en fin de nom : « x.bat. » est bien un .bat.
    if os.path.basename(str(path)).rstrip(". ").lower().endswith(_PROGRAMMES):
        raise MError("MiniLab refuse de créer ou de modifier un fichier qui peut s'exécuter (.bat, .exe, .sh…).")
    try:
        confiance.verifier(str(path))
    except PermissionError:
        raise MError("Écriture refusée : ce script n'est pas autorisé à modifier des fichiers hors de son dossier.")
