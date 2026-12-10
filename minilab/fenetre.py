"""Ouverture de la fenêtre de MiniLab : navigateur « application » allégé, taille et position mémorisées.
Tout est ici (et non dans le lanceur) pour que les mises à jour puissent l'améliorer."""
import os
import shutil
import subprocess
import sys
import webbrowser

from . import donnees

MIN_W, MIN_H = 900, 560              # en dessous, l'interface devient illisible
FILE = "fenetre.json"
LIGHT = ["--no-first-run", "--no-default-browser-check", "--disable-extensions", "--disable-sync", "--disable-default-apps",
         "--disable-background-networking", "--disable-component-update", "--disable-breakpad", "--disable-client-side-phishing-detection",
         "--disable-features=Translate,OptimizationHints,MediaRouter,InterestFeedContentSuggestions", "--metrics-recording-only",
         "--password-store=basic", "--disable-notifications"]


def virtual_screen():
    """(gauche, haut, droite, bas) de l'ensemble des écrans, ou None si inconnu."""
    if os.name == "nt":
        try:
            import ctypes
            m = ctypes.windll.user32.GetSystemMetrics
            left, top, w, h = m(76), m(77), m(78), m(79)
            if w > 0 and h > 0:
                return left, top, left + w, top + h
        except Exception:
            pass
    return None


def work_area():
    """Zone de travail de l'écran principal (sans la barre des tâches), ou None."""
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes
            rect = wintypes.RECT()
            if ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0):   # SPI_GETWORKAREA
                return rect.left, rect.top, rect.right, rect.bottom
        except Exception:
            pass
    return None


def default_geometry(area=None):
    """Première ouverture : fenêtre centrée à 85 % de la zone de travail ; maximisée si l'écran est petit."""
    area = area or work_area()
    if not area:
        return {"w": 1280, "h": 800, "x": 60, "y": 40, "max": False}
    left, top, right, bottom = area
    aw, ah = right - left, bottom - top
    if aw < 1280 or ah < 720:
        return {"w": aw, "h": ah, "x": left, "y": top, "max": True}
    w, h = int(aw * 0.85), int(ah * 0.85)
    return {"w": w, "h": h, "x": left + (aw - w) // 2, "y": top + (ah - h) // 2, "max": False}


def valid(geom, screen=None):
    """La géométrie mémorisée est-elle exploitable (nombres sensés, au moins en partie visible) ?"""
    try:
        w, h, x, y = (int(geom[k]) for k in ("w", "h", "x", "y"))
    except (KeyError, TypeError, ValueError):
        return False
    if w < MIN_W or h < MIN_H or w > 10000 or h > 6000:
        return False
    screen = screen if screen is not None else virtual_screen()
    if screen:
        left, top, right, bottom = screen
        # au moins 200 × 100 pixels de la fenêtre doivent tomber sur un écran existant
        if min(x + w, right) - max(x, left) < 200 or min(y + h, bottom) - max(y, top) < 100:
            return False
    elif x < -3000 or y < -3000 or x > 10000 or y > 8000:
        return False
    return True


def chosen_geometry(extra=0, screen=None, area=None):
    """Géométrie à utiliser : la dernière (si réglage et valide), sinon celle par défaut ; décalée pour les fenêtres suivantes."""
    mode = donnees.settings().get("fenetre_lancement", "derniere")
    saved = donnees.load(FILE, {})
    if mode == "maximisee":
        geom = dict(default_geometry(area), max=True)
    elif mode == "standard":
        geom = dict(default_geometry(area), max=False)
    elif valid(saved, screen):
        geom = {"w": int(saved["w"]), "h": int(saved["h"]), "x": int(saved["x"]), "y": int(saved["y"]), "max": bool(saved.get("max"))}
    else:
        geom = default_geometry(area)
    if extra and not geom["max"]:
        geom["x"] += 32 * extra
        geom["y"] += 32 * extra
    return geom


def remember(data):
    """Enregistre la géométrie envoyée par la fenêtre (taille et position réelles, état maximisé)."""
    try:
        keep = {k: int(data[k]) for k in ("w", "h", "x", "y")}
    except (KeyError, TypeError, ValueError):
        return
    old = donnees.load(FILE, {})
    if data.get("max"):                                   # maximisée : on garde la taille « normale » d'avant
        keep = {k: old.get(k, keep[k]) for k in keep}
        keep["max"] = True
    else:
        if keep["w"] < MIN_W or keep["h"] < MIN_H:
            return
        keep["max"] = False
    if keep != old:
        donnees.save(FILE, keep)


def browsers():
    names = ("msedge", "chrome", "google-chrome", "chromium", "google-chrome-stable", "chromium-browser", "microsoft-edge", "brave-browser")
    found = [shutil.which(n) for n in names]
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
        if base:
            found += [os.path.join(base, r"Microsoft\Edge\Application\msedge.exe"), os.path.join(base, r"Google\Chrome\Application\chrome.exe")]
    found.append("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    return [e for e in found if e and os.path.isfile(e)]


ECONOMY = ["--disable-gpu", "--renderer-process-limit=1"]      # environ 10 % de mémoire en moins ; l'interface reste fluide


def command(exe, url, geom, profile, economy=False):
    args = [exe, f"--app={url}", f"--user-data-dir={profile}"] + LIGHT + (ECONOMY if economy else [])
    if geom["max"]:
        args.append("--start-maximized")
    else:
        args += [f"--window-size={geom['w']},{geom['h']}", f"--window-position={geom['x']},{geom['y']}"]
    return args


def open_window(url, extra=0):
    """Ouvre la fenêtre. Renvoie True si un navigateur a été lancé (sinon le navigateur par défaut est utilisé)."""
    geom = chosen_geometry(extra)
    profile = os.path.join(donnees.folder(), "navigateur")
    economy = bool(donnees.settings().get("economie_memoire", True))
    for exe in browsers():
        try:
            subprocess.Popen(command(exe, url, geom, profile, economy), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except OSError:
            continue
    webbrowser.open(url)
    return True
