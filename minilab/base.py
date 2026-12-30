"""La « base » : le MiniLab.exe posé par l'installateur Windows et ses bibliothèques.

Les mises à jour courantes ne la changent pas. Quand elle doit changer, MiniLab télécharge le nouvel installateur,
vérifie la signature de l'auteur et l'empreinte, puis l'installe par-dessus l'ancien après un accord explicite.
"""
import hashlib
import json
import os
import subprocess
import sys

from . import donnees, maj, signature

DESCRIPTION_URL = "https://raw.githubusercontent.com/CoderNoo/MiniLab1.2.0/main/installateur.json"
RELEASES = "https://github.com/CoderNoo/MiniLab1.2.0/releases/download/setup-"
NOM = "MiniLab-Setup.exe"
LIMITE = 300 * 1024 * 1024
CLE_WINDOWS = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\{7E0C7B52-2B7C-4F3A-9D41-5A1C6E9B2F10}_is1"


def installee():
    """Vrai pour un MiniLab posé par l'installateur Windows (pas la version .zip, pas Linux)."""
    return (os.name == "nt" and getattr(sys, "frozen", False)
            and os.path.isfile(os.path.join(os.path.dirname(sys.executable), "unins000.exe")))


def version_base():
    with open(os.path.join(sys._MEIPASS, "app", "version.json"), encoding="utf-8") as f:
        return json.load(f)["version"]


def controler(info):
    """La description doit désigner un installateur des releases officielles et porter la signature de l'auteur."""
    if not isinstance(info, dict) or not all(isinstance(info.get(k), str) for k in ("version", "url", "sha256")):
        raise ValueError("Description de l'installateur incomplète.")
    version = info["version"]
    maj.version_tuple(version)
    if info["url"] != f"{RELEASES}{version}/{NOM}":
        raise ValueError("Adresse de l'installateur inattendue : refusée.")
    sig = signature._hex(str(info.get("signature", "")), 64)
    if not (signature.enabled() and sig and signature.verify(
            signature.signing_key(), signature.update_message(version, info["url"], info["sha256"]), sig)):
        raise ValueError("Cet installateur n'est pas signé par l'auteur de MiniLab : il est refusé.")
    return info


def _description():
    return controler(json.loads(maj.download(DESCRIPTION_URL).decode("utf-8-sig")))


def verifier():
    """Dit si une base plus récente est proposée. Ne télécharge que la petite description."""
    if not installee():
        return {"available": False}
    try:
        info = _description()
    except ValueError as e:
        if "erreur 404" not in str(e):
            raise
        return {"available": False}                   # aucun installateur publié pour l'instant : rien à proposer
    actuelle = version_base()
    return {"available": maj.version_tuple(info["version"]) > maj.version_tuple(actuelle),
            "version": info["version"], "current": actuelle}


def telecharger():
    """Télécharge et vérifie le nouvel installateur ; rend son chemin."""
    maj.report_step("recherche")
    info = _description()
    if maj.version_tuple(info["version"]) <= maj.version_tuple(version_base()):
        raise ValueError("Votre installation est déjà à jour.")
    maj.report_step("recherche", note="Adresse officielle et signature de l'auteur valides")
    data = maj.download(info["url"], "telechargement", LIMITE)
    maj.report_step("empreinte")
    if hashlib.sha256(data).hexdigest() != info["sha256"].lower():
        raise ValueError("Installateur endommagé ou modifié (empreinte incorrecte). Rien n'a été installé.")
    maj.report_step("empreinte", note="SHA-256 identique à celui signé")
    dossier = os.path.join(donnees.folder(), "installateur")
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, NOM)
    with open(chemin + ".tmp", "wb") as f:
        f.write(data)
    os.replace(chemin + ".tmp", chemin)
    return chemin


def lancer(chemin):
    """Installe par-dessus l'ancienne base, sans droits administrateur ; l'installateur relance MiniLab."""
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    env.pop("MINILAB_RESTART", None)
    subprocess.Popen([chemin, "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS", "/RELANCE=1"],
                     env=env, close_fds=True, creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))


def inscrire_version():
    """Affiche la version réellement utilisée dans Paramètres > Applications de Windows (registre de l'utilisateur)."""
    if not installee():
        return
    try:
        import winreg
        acces = winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CLE_WINDOWS, 0, acces) as cle:
            if winreg.QueryValueEx(cle, "DisplayVersion")[0] != maj.current():
                winreg.SetValueEx(cle, "DisplayVersion", 0, winreg.REG_SZ, maj.current())
    except OSError:
        pass                                          # affichage seulement : jamais bloquant
