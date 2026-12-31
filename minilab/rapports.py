"""Rapports de panne de MiniLab (les fautes du programme de l'utilisateur n'en font pas partie).

Principe : un rapport ne contient AUCUN texte libre. Chaque champ est un identifiant de forme imposée (type de l'erreur,
fichier de MiniLab, numéro de ligne, fonction de MiniLab). Ni message d'erreur, ni script, ni nom de variable ou de fichier,
ni nom d'utilisateur ne peuvent donc s'y trouver. Le rapport reste sur l'ordinateur tant que l'utilisateur ne l'a pas permis.

Sécurité : la réponse du serveur n'est jamais lue ni exécutée. Une correction n'arrive que par une mise à jour signée.
"""
import faulthandler
import hashlib
import json
import os
import platform
import re
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request

from . import donnees, maj

ADRESSE = "https://minilab-opal.vercel.app/api/rapport"
FICHIER, NATIF = "rapports.json", "panne.log"
MAXIMUM, CADRES, TAILLE = 20, 12, 6000
NOM = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,59}")
FONCTION = re.compile(r"[A-Za-z_<][A-Za-z0-9_<>.]{0,59}")
CODE_MINILAB = re.compile(r"(minilab/[a-z0-9_]+\.py|ui/[a-z0-9_]+\.js)")
PREVENIR = []                      # fonctions appelées quand un nouveau rapport apparaît
_verrou = threading.RLock()
_fichier_natif = None


def _version():
    try:
        return maj.current()
    except Exception:
        return "0"


def _systeme():
    if os.name == "nt":
        build = platform.version().split(".")[-1]
        return f"Windows {11 if build.isdigit() and int(build) >= 22000 else platform.release()}"[:20]
    return {"Linux": "Linux", "Darwin": "macOS"}.get(platform.system(), "autre")


def _cadre(chemin, ligne, fonction):
    """Ne garde que les lignes du code de MiniLab ; tout le reste (bibliothèques, extensions) n'est qu'un nom."""
    chemin = str(chemin).replace("\\", "/")
    m = re.search(r"/(minilab/[a-z0-9_]+\.py|ui/[a-z0-9_]+\.js)$", "/" + chemin)
    if m and "/extensions/" not in chemin and "site-packages" not in chemin:
        return {"fichier": m.group(1), "ligne": int(ligne), "fonction": fonction if FONCTION.fullmatch(fonction or "") else "?"}
    return None


def composer(genre, cadres, origine="moteur"):
    cadres = [c for c in cadres if c][-CADRES:]
    genre = genre if NOM.fullmatch(genre or "") else "Erreur"
    empreinte = hashlib.sha256(json.dumps([genre, origine, [(c["fichier"], c["ligne"]) for c in cadres]]).encode()).hexdigest()[:16]
    return {"format": 1, "empreinte": empreinte, "version": _version(), "systeme": _systeme(),
            "python": "%d.%d" % sys.version_info[:2], "installe": bool(getattr(sys, "frozen", False)),
            "origine": origine, "genre": genre, "cadres": cadres}


def capturer(exc, origine="moteur"):
    """Note une panne interne ; ne lève jamais d'erreur (un rapport ne doit pas aggraver une panne)."""
    try:
        cadres = [_cadre(f.filename, f.lineno, f.name) for f in traceback.extract_tb(exc.__traceback__)]
        return _ajouter(composer(type(exc).__name__, cadres, origine))
    except Exception:
        return None


def capturer_fenetre(genre, fichier, ligne):
    """Panne de l'interface (JavaScript) : seuls le type, le fichier de MiniLab et la ligne sont retenus."""
    try:
        nom = "ui/" + str(fichier).split("?")[0].rsplit("/", 1)[-1]
        if not CODE_MINILAB.fullmatch(nom) or not os.path.isfile(os.path.join(maj.CODE, *nom.split("/"))):
            return None
        return _ajouter(composer(str(genre), [{"fichier": nom, "ligne": max(0, int(ligne)), "fonction": "?"}], "fenetre"))
    except Exception:
        return None


def lire():
    with _verrou:
        liste = donnees.load(FICHIER, [])
        return [r for r in liste if isinstance(r, dict) and "rapport" in r] if isinstance(liste, list) else []


def _ajouter(rapport):
    with _verrou:
        liste = lire()
        for r in liste:
            if r["rapport"]["empreinte"] == rapport["empreinte"] and r["rapport"]["version"] == rapport["version"]:
                r["fois"] = min(r.get("fois", 1) + 1, 999)
                donnees.save(FICHIER, liste)
                return rapport["empreinte"]
        liste.append({"date": time.strftime("%Y-%m-%d"), "fois": 1, "etat": "attente", "rapport": rapport})
        donnees.save(FICHIER, liste[-MAXIMUM:])
    for prevenir in list(PREVENIR):
        try:
            prevenir()
        except Exception:
            pass
    return rapport["empreinte"]


def en_attente():
    return [r for r in lire() if r.get("etat") == "attente"]


def marquer(empreintes, etat):
    with _verrou:
        liste = lire()
        for r in liste:
            if r["rapport"]["empreinte"] in empreintes:
                r["etat"] = etat
        donnees.save(FICHIER, liste)


def effacer():
    donnees.remove(FICHIER)


class _SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


def adresse():
    essai = os.environ.get("MINILAB_RAPPORT_URL", "")
    return essai if essai.startswith("http://127.0.0.1:") else ADRESSE


def envoyer(interdit=False):
    """Envoie les rapports en attente ; renvoie le nombre envoyé. « interdit » : mode fantôme ou examen."""
    if interdit or maj.GHOST:
        return 0
    envoyes = []
    ouvrir = urllib.request.build_opener(_SansRedirection).open
    for r in en_attente():
        corps = json.dumps(r["rapport"]).encode()
        if len(corps) > TAILLE:
            marquer([r["rapport"]["empreinte"]], "refuse")
            continue
        requete = urllib.request.Request(adresse(), data=corps, method="POST",
                                         headers={"Content-Type": "application/json", "User-Agent": "MiniLab"})
        try:
            with ouvrir(requete, timeout=8) as reponse:          # la réponse n'est pas lue : seul le code compte
                if reponse.status in (200, 201):
                    envoyes.append(r["rapport"]["empreinte"])
        except urllib.error.HTTPError as e:
            if e.code in (400, 413):                             # rapport jugé invalide : ne pas insister
                marquer([r["rapport"]["empreinte"]], "refuse")
            else:
                break
        except Exception:
            break                                                # hors connexion : on réessaiera
    marquer(envoyes, "envoye")
    return len(envoyes)


LONGUEUR = 1500                    # même limite que le serveur
_dernier_message = 0.0


def masquer(texte):
    """Retire d'un message écrit à la main les adresses, les chemins, le nom d'utilisateur et les longues clés."""
    texte = str(texte)[:4 * LONGUEUR]          # borné avant les recherches de motifs, qui ralentissent sur un texte immense
    texte = "".join(c for c in texte.replace("\r", "") if c == "\n" or c.isprintable()).strip()
    texte = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "<adresse>", texte)
    texte = re.sub(r"(\b[A-Za-z]:[\\/]|\\\\|(?<![\w.])~?/(?=[\w.-]+/))[^\n]*", "<chemin>", texte)
    texte = re.sub(r"\b(?=[A-Za-z_-]*\d)[A-Za-z0-9_-]{24,}\b", "<clé>", texte)
    utilisateur = os.path.basename(os.path.expanduser("~"))
    if len(utilisateur) > 2:
        texte = re.sub(r"(?i)\b" + re.escape(utilisateur) + r"\b", "<utilisateur>", texte)
    return texte


def message(texte, technique=True):
    """Le contenu exact d'un message à l'auteur, tel qu'il est montré puis envoyé."""
    texte = masquer(texte)
    if len(texte) < 10:
        raise ValueError("Décrivez le problème en quelques mots (10 caractères au minimum).")
    if len(texte) > LONGUEUR:
        raise ValueError(f"Message trop long : {LONGUEUR} caractères au maximum.")
    return {"format": 2, "version": _version(), "systeme": _systeme() if technique else "",
            "python": "%d.%d" % sys.version_info[:2] if technique else "", "message": texte}


def envoyer_message(contenu, interdit=False):
    """Envoie un message relu par l'utilisateur et rend son numéro de référence."""
    global _dernier_message
    if interdit or maj.GHOST:
        raise ValueError("Envoi désactivé en mode fantôme ou en mode examen.")
    if time.monotonic() - _dernier_message < 60 and _dernier_message:
        raise ValueError("Un message vient de partir : attendez une minute.")
    corps = json.dumps(contenu, ensure_ascii=False).encode()
    requete = urllib.request.Request(adresse(), data=corps, method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": "MiniLab"})
    try:
        with urllib.request.build_opener(_SansRedirection).open(requete, timeout=10) as reponse:
            if reponse.status not in (200, 201):
                raise ValueError("Le serveur a refusé le message.")
    except urllib.error.HTTPError as e:
        raise ValueError("La boîte de réception est pleine : réessayez plus tard." if e.code == 429 else
                         "Le serveur a refusé le message.") from None
    except (OSError, urllib.error.URLError):
        raise ValueError("Envoi impossible (pas de connexion ?). Copiez le message pour l'envoyer plus tard.") from None
    _dernier_message = time.monotonic()
    return hashlib.sha256(contenu["message"].encode()).hexdigest()[:16]


def apercu():
    """Ce que la fenêtre affiche : le contenu exact, et la ligne de code de MiniLab concernée."""
    sortie = []
    for r in lire():
        lignes = []
        for c in r["rapport"]["cadres"]:
            try:
                with open(os.path.join(maj.CODE, *c["fichier"].split("/")), encoding="utf-8") as f:
                    lignes.append(f.read().split("\n")[c["ligne"] - 1].strip()[:200])
            except (OSError, IndexError):
                lignes.append("")
        sortie.append({**r, "lignes": lignes})
    return sortie


def installer():
    """Au démarrage : pannes des fils d'arrière-plan, et pannes brutales (moteur arrêté net) de la séance précédente."""
    global _fichier_natif
    ancien = threading.excepthook

    def fil(args):
        if args.exc_value is not None and not isinstance(args.exc_value, (SystemExit, KeyboardInterrupt)):
            capturer(args.exc_value, "fil")
        ancien(args)
    threading.excepthook = fil
    chemin = os.path.join(donnees.folder(), NATIF)
    try:
        with open(chemin, encoding="utf-8", errors="replace") as f:
            trace = f.read(20_000)
    except OSError:
        trace = ""
    try:
        if trace.strip():
            cadres = [_cadre(f, l, n) for f, l, n in re.findall(r'File "([^"]+)", line (\d+) in (\S+)', trace)]
            _ajouter(composer("PanneNative", cadres[::-1], "natif"))
        _fichier_natif = open(chemin, "w", encoding="utf-8")
        faulthandler.enable(_fichier_natif, all_threads=False)
    except (OSError, ValueError, RuntimeError):
        pass
