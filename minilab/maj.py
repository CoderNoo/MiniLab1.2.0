"""Mises à jour de MiniLab, en ligne (adresse choisie dans les paramètres) ou par fichier .zip.

Rien n'est envoyé : MiniLab télécharge seulement le fichier de description puis l'archive.
"""
import hashlib
import io
import json
import os
import re
import shutil
import urllib.request
import zipfile
from urllib.parse import urljoin

from . import donnees

CODE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_SIZE = 20_000_000
ALLOWED = re.compile(r"^(version\.json|minilab/\w+\.py|ui/\w+\.(html|js|css|png|ico))$")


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


def download(url):
    if not allowed_address(url):
        raise ValueError("L'adresse de mise à jour doit commencer par https://")
    request = urllib.request.Request(url, headers={"User-Agent": "MiniLab", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(request, timeout=15) as response:
        if not allowed_address(response.geturl()):
            raise ValueError("Redirection non sécurisée refusée.")
        data = response.read(MAX_SIZE + 1)
    if len(data) > MAX_SIZE:
        raise ValueError("Fichier de mise à jour trop volumineux.")
    return data


def check(url):
    info = json.loads(download(url).decode("utf-8-sig"))
    newer = version_tuple(info["version"]) > version_tuple(current())
    return {"available": newer, "version": info["version"], "notes": str(info.get("notes", "")),
            "current": current()}


def install_online(url):
    info = json.loads(download(url).decode("utf-8-sig"))
    data = download(urljoin(url, info["url"]))
    if hashlib.sha256(data).hexdigest() != info["sha256"].lower():
        raise ValueError("Archive endommagée ou modifiée (empreinte incorrecte). Rien n'a été installé.")
    return install(data)


def install(data):
    """Vérifie puis installe une archive de mise à jour.  Active au prochain démarrage."""
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
        names = [n for n in archive.namelist() if not n.endswith("/")]
        version = json.loads(archive.read("version.json").decode("utf-8-sig"))["version"]
    except (zipfile.BadZipFile, KeyError):
        raise ValueError("Ce fichier n'est pas une mise à jour MiniLab.")
    if any(not ALLOWED.match(n) for n in names) or sum(i.file_size for i in archive.infolist()) > MAX_SIZE:
        raise ValueError("Archive refusée : elle contient des fichiers inattendus.")
    if not {"minilab/serveur.py", "minilab/__init__.py", "ui/index.html", "ui/app.js"} <= set(names):
        raise ValueError("Archive de mise à jour incomplète.")
    if version_tuple(version) <= version_tuple(current()):
        raise ValueError(f"La version {version} n'est pas plus récente que la vôtre ({current()}).")
    for name in names:
        if name.endswith(".py"):
            compile(archive.read(name).decode("utf-8-sig"), name, "exec")
    root = os.path.join(donnees.folder(), "maj")
    target = os.path.join(root, version)
    temp = target + ".tmp"
    shutil.rmtree(temp, ignore_errors=True)
    archive.extractall(temp)
    shutil.rmtree(target, ignore_errors=True)
    os.replace(temp, target)
    return version


def restore():
    """Revient à la version installée à l'origine."""
    shutil.rmtree(os.path.join(donnees.folder(), "maj"), ignore_errors=True)
