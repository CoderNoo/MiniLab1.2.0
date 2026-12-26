"""Seconde voie de mise à jour : utilisée si la première tombe, et jamais sans la signature de l'auteur."""
import json, os, sys, tempfile
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab import donnees, maj, signature  # noqa: E402

bad = []
def check(nom, ok):
    print(("OK    " if ok else "ECHEC ") + nom)
    if not ok: bad.append(nom)

vus, reponses, signe = [], {}, {"bon"}
def download(url, step=None, limit=0):
    vus.append(url)
    if url not in reponses: raise ValueError("Impossible de joindre le serveur")
    return json.dumps(reponses[url]).encode()
def verifier(info):
    if info.get("signature") not in signe: raise ValueError("Signature invalide")
maj.download, signature.check_manifest, signature.enabled, signature.mirror = download, verifier, lambda: True, lambda: None
principal, secours = donnees.UPDATE_URL, donnees.MIRROR_URL
bon = {"version": "9.9.9", "url": "mises-a-jour/x.zip", "sha256": "0" * 64, "signature": "bon"}

reponses[principal] = bon
check("GitHub répond : le secours n'est pas contacté", maj.fetch_manifest(principal)[0] == principal and vus == [principal])
reponses.clear(); reponses[secours] = bon
check("GitHub bloqué : le secours prend le relais", maj.fetch_manifest(principal)[0] == secours)
reponses[secours] = dict(bon, signature="faux")
try: maj.fetch_manifest(principal); check("secours mal signé refusé", False)
except ValueError as e: check("secours mal signé refusé", "joindre" in str(e))
reponses[principal] = dict(bon, signature="faux"); reponses[secours] = bon
check("GitHub détourné (mauvaise signature) : secours signé", maj.fetch_manifest(principal)[0] == secours)
check("archive du secours acceptée", maj.official_file(secours, "https://minilab-opal.vercel.app/mises-a-jour/x.zip"))
check("autre site refusé", not maj.official_file(secours, "https://exemple.com/x.zip"))
check("redirection ailleurs refusée", not maj.official_redirect(secours, "https://exemple.com/x.zip")
      and not maj.official_redirect(secours, "https://minilab-opal.vercel.app.exemple.com/x"))
signature.enabled = lambda: False
check("sans signature, pas de secours intégré", maj.fallbacks() == [])
print(bad if bad else "secours de mise à jour : tout est bon")
sys.exit(1 if bad else 0)
