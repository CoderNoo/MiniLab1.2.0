"""Mises à jour de MiniLab, en ligne (adresse choisie dans les paramètres) ou par fichier .zip.

Rien n'est envoyé : MiniLab télécharge seulement le fichier de description puis l'archive.
"""
import hashlib
import http.client
import io
import json
import os
import re
import shutil
import threading
import urllib.error
import urllib.request
import zipfile
from urllib.parse import urljoin, urlparse

from . import donnees, signature

CODE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_SIZE = 20_000_000
ALLOWED = re.compile(r"^(version\.json|minilab/\w+\.py|ui/\w+\.(html|js|css|png|ico))$")


# avancement de l'installation en cours, lu par la fenêtre
PROGRESS = {"step": "", "done": 0, "total": 0, "notes": {}}
BUSY = threading.Lock()


def report_step(step, done=0, total=0, note=None, of=None):
    """Étape en cours ; « note » est le résultat d'un contrôle réussi, affiché à l'utilisateur (« of » : l'étape contrôlée)."""
    PROGRESS.update(step=step, done=done, total=total)
    if note:
        PROGRESS["notes"][of or step] = note


def exclusive(action, *args):
    """Une seule installation à la fois."""
    if not BUSY.acquire(blocking=False):
        raise ValueError("Une mise à jour est déjà en cours.")
    try:
        PROGRESS["notes"] = {}
        report_step("recherche")
        return action(*args)
    finally:
        BUSY.release()


def version_tuple(v):
    if not re.fullmatch(r"\d+(\.\d+){0,3}", str(v)):
        raise ValueError(f"Numéro de version invalide : {v}")
    return tuple(int(x) for x in str(v).split("."))


def current():
    with open(os.path.join(CODE, "version.json"), encoding="utf-8") as f:
        return json.load(f)["version"]


def allowed_address(url):
    # http seulement pour un serveur local (essais)
    return url.startswith("https://") or re.match(r"http://(127\.0\.0\.1|localhost)[:/]", url)


# adresses d'où une mise à jour peut venir : le dépôt officiel et lui seul
OFFICIAL = ("https://raw.githubusercontent.com/CoderNoo/MiniLab1.2.0/",
            "https://github.com/CoderNoo/MiniLab1.2.0/releases/download/")


def official_file(manifest_url, file_url):
    if manifest_url.startswith("http://127.0.0.1:"):          # essais
        return file_url.startswith(manifest_url.rsplit("/", 1)[0] + "/")
    bases = OFFICIAL + tuple(u.rsplit("/", 1)[0] + "/" for u in fallbacks())
    return file_url.startswith(bases) and "/../" not in file_url and "%2e" not in file_url.lower()


def official_redirect(url, final):
    """Après redirection, on doit rester chez GitHub."""
    if url.startswith("http://127.0.0.1:"):
        return final.startswith("http://127.0.0.1:")
    host = urlparse(final).hostname or ""
    if host == "github.com" or host.endswith(".githubusercontent.com"):
        return final.startswith("https://")
    replis = [urlparse(u).hostname for u in fallbacks()]
    return final.startswith("https://") and any(host == r or host.endswith("." + r) for r in replis)


def fallbacks():
    """Adresses de secours : celle annoncée et signée par la clé de secours, puis le site intégré à MiniLab.
    Sans vérification de signature active, aucune adresse intégrée n'est acceptée."""
    found = [signature.mirror(), donnees.MIRROR_URL if signature.enabled() else None]
    return [u for u in found if u]


GHOST = False          # mode fantôme : aucune connexion, quoi qu'il arrive (réglé par le serveur)


class GhostMode(ValueError):
    pass


def download(url, step=None, limit=MAX_SIZE):
    if GHOST:
        raise GhostMode("Mode fantôme actif : MiniLab ne contacte aucun serveur. Désactivez-le dans Paramètres > Confidentialité.")
    if not allowed_address(url):
        raise ValueError("L'adresse de mise à jour doit commencer par https://")
    request = urllib.request.Request(url, headers={"User-Agent": "MiniLab", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            if not official_redirect(url, response.geturl()):
                raise ValueError("Redirection hors de GitHub refusée.")
            length = response.headers.get("Content-Length", "")
            total = int(length) if length.isdigit() else 0
            if total > limit:
                raise ValueError("Fichier de mise à jour trop volumineux.")
            data = bytearray()
            while len(data) <= limit:
                if step:
                    report_step(step, len(data), total)
                block = response.read1(16384)
                if not block:
                    break
                data += block
            if total and len(data) < total:
                raise ValueError("Téléchargement interrompu : réessayez. Rien n'a été installé.")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise ValueError("Fichier de mise à jour introuvable (erreur 404) : le dépôt doit être public "
                             "et l'adresse exacte.")
        raise ValueError(f"Le serveur de mise à jour a répondu : erreur {e.code}.")
    except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError) as e:
        if "CERTIFICATE" in str(e):
            raise ValueError("Connexion sécurisée refusée (certificat). Vérifiez la date du PC et Windows Update."
                             f"\nDétail : {e}")
        raise ValueError("Impossible de joindre le serveur : vérifiez la connexion à Internet.")
    if len(data) > limit:
        raise ValueError("Fichier de mise à jour trop volumineux.")
    return bytes(data)


def fetch_manifest(url):
    """Lit le fichier de description ; si l'adresse officielle ne répond plus, essaie les adresses de secours.
    La signature de l'auteur est exigée quelle que soit la voie : un site de secours détourné ne peut rien faire installer."""
    official = url == donnees.UPDATE_URL
    failure = None
    for address in [url] + [u for u in (fallbacks() if official else [signature.mirror()]) if u and u != url]:
        try:
            info = json.loads(download(address).decode("utf-8-sig"))
            if not isinstance(info, dict):
                raise ValueError("Fichier de description illisible.")
            signature.check_manifest(info)
        except GhostMode:
            raise
        except (ValueError, KeyError) as e:
            failure = failure or e                         # le message de la voie principale est le plus utile
            continue
        info["_signee"] = signature.enabled()
        return address, info
    raise failure if isinstance(failure, ValueError) else ValueError("Fichier de description incomplet.")


def check(url):
    url, info = fetch_manifest(url)
    newer = version_tuple(info["version"]) > version_tuple(current())
    from . import garde
    return {"failed": garde.failed(info["version"]), "available": newer, "version": info["version"], "notes": str(info.get("notes", "")),
            "current": current()}


def install_online(url):
    report_step("recherche")
    url, info = fetch_manifest(url)
    address = urljoin(url, info["url"])
    if not official_file(url, address):
        raise ValueError("Cette mise à jour ne vient pas du dépôt officiel : elle est refusée.")
    report_step("recherche", note="Adresse officielle vérifiée" + (" · signature de l'auteur valide" if info.get("_signee") else ""))
    data = download(address, "telechargement")
    report_step("telechargement", len(data), len(data), note=f"{len(data) // 1024} Ko reçus en entier")
    report_step("empreinte")
    digest = hashlib.sha256(data).hexdigest()
    if digest != info["sha256"].lower():
        raise ValueError("Archive endommagée ou modifiée (empreinte incorrecte). Rien n'a été installé.")
    report_step("empreinte", note="SHA-256 identique à celui annoncé : " + digest[:16] + "…")
    return install(data, str(info["version"]))


def install(data, expected=None):
    """Vérifie puis installe une archive de mise à jour.  Active au prochain démarrage."""
    report_step("contenu")
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
        names = [n for n in archive.namelist() if not n.endswith("/")]
        version = json.loads(archive.read("version.json").decode("utf-8-sig"))["version"]
    except (zipfile.BadZipFile, KeyError):
        raise ValueError("Ce fichier n'est pas une mise à jour MiniLab.")
    if expected is not None and str(version) != expected:
        raise ValueError(f"L'archive contient la version {version} et non la {expected} annoncée : refusée.")
    if any(not ALLOWED.match(n) for n in names) or sum(i.file_size for i in archive.infolist()) > MAX_SIZE:
        raise ValueError("Archive refusée : elle contient des fichiers inattendus.")
    if not {"minilab/serveur.py", "minilab/__init__.py", "ui/index.html", "ui/app.js"} <= set(names):
        raise ValueError("Archive de mise à jour incomplète.")
    if version_tuple(version) <= version_tuple(current()):
        raise ValueError(f"La version {version} n'est pas plus récente que la vôtre ({current()}).")
    for name in names:
        if name.endswith(".py"):
            compile(archive.read(name).decode("utf-8-sig"), name, "exec")
    listed = json.loads(archive.read("version.json").decode("utf-8-sig")).get("fichiers")
    if isinstance(listed, dict):                       # 1.2.9 et suivantes : chaque fichier doit avoir l'empreinte annoncée
        wrong = [n for n in names if n != "version.json" and listed.get(n) != hashlib.sha256(archive.read(n)).hexdigest()]
        if wrong or set(listed) != set(names) - {"version.json"}:
            raise ValueError("Archive refusée : le contenu ne correspond pas à sa liste d'empreintes. Rien n'a été installé.")
    report_step("contenu", note=f"{len(names)} fichiers conformes, code Python valide" + (", empreintes de chaque fichier exactes" if isinstance(listed, dict) else ""))
    report_step("installation")
    root = os.path.join(donnees.folder(), "maj")
    target = os.path.join(root, version)
    temp = target + ".tmp"
    shutil.rmtree(temp, ignore_errors=True)
    archive.extractall(temp)
    shutil.rmtree(target, ignore_errors=True)
    os.replace(temp, target)
    from . import garde
    garde.forget(version)
    report_step("installation", note="Installée à côté de l'ancienne version ; retour automatique si elle ne démarre pas")
    report_step("termine")
    return version


def restore():
    """Revient à la version installée à l'origine."""
    shutil.rmtree(os.path.join(donnees.folder(), "maj"), ignore_errors=True)
