"""Scripts venus d'ailleurs (1.3.5) : un fichier .m que vous n'avez ni écrit dans MiniLab ni autorisé
doit demander votre accord avant d'écrire ou de supprimer hors de son dossier."""
import contextlib
import hashlib
import os
import threading

from . import donnees

FICHIER, LIMITE = "confiance.json", 3000
_courant = threading.local()


def empreinte(texte):
    texte = texte.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(texte.encode("utf-8", "replace")).hexdigest()


def autorise(texte):
    return empreinte(texte) in donnees.load(FICHIER, [])


def autoriser(texte):
    liste, e = donnees.load(FICHIER, []), empreinte(texte)
    if e not in liste:
        try:
            donnees.save(FICHIER, (liste + [e])[-LIMITE:])
        except OSError:
            pass


@contextlib.contextmanager
def execution(texte, chemin, demander):
    """Surveille les écritures pendant l'exécution d'un fichier non autorisé. Le premier script surveillé
    le reste pour tout ce qu'il appelle."""
    if getattr(_courant, "garde", None) or autorise(texte):
        yield
        return
    _courant.garde = {"texte": texte, "nom": os.path.basename(chemin), "dossier": os.path.dirname(os.path.abspath(chemin)),
                      "demander": demander}
    try:
        yield
    finally:
        _courant.garde = None


def verifier(chemin):
    """Appelé avant chaque écriture : lève PermissionError si l'utilisateur refuse."""
    garde = getattr(_courant, "garde", None)
    if not garde:
        return
    cible, base = os.path.normcase(os.path.realpath(chemin)), os.path.normcase(os.path.realpath(garde["dossier"]))
    if cible == base or cible.startswith(base.rstrip("\\/") + os.sep):
        return
    reponse = garde["demander"](f"« {garde['nom']} » n'a pas été écrit ici et veut modifier un fichier hors de son dossier :\n"
                                f"  {os.path.abspath(chemin)}\nAutoriser ce script ? (o/n) ")
    if str(reponse).strip().lower() not in ("o", "oui", "y", "yes"):
        raise PermissionError("refus")
    autoriser(garde["texte"])
    _courant.garde = None
