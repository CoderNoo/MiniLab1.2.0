"""Base Windows : seul un installateur signé, d'une release officielle et à l'empreinte exacte est lancé."""
import hashlib, json, os, sys, tempfile
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab import base, maj, signature

bad = []
def check(name, ok):
    print(("OK    " if ok else "ECHEC ") + name)
    if not ok: bad.append(name)
def refuse(name, action):
    try: action(); check(name, False)
    except ValueError: check(name, True)

exe = b"MZ faux installateur"
info = {"version": "9.0.0", "url": base.RELEASES + "9.0.0/" + base.NOM, "sha256": hashlib.sha256(exe).hexdigest(), "signature": "00" * 64}
attendu = signature.update_message(info["version"], info["url"], info["sha256"])
# signature simulée : seule la description exacte est acceptée (la vérification Ed25519 a ses propres essais)
signature.enabled = lambda: True
signature.signing_key = lambda: b"k" * 32
signature.verify = lambda key, message, sig: message == attendu

check("description signée acceptée", base.controler(dict(info)) is not None)
refuse("empreinte changée après signature", lambda: base.controler(dict(info, sha256="0" * 64)))
refuse("version changée après signature", lambda: base.controler(dict(info, version="9.0.1", url=base.RELEASES + "9.0.1/" + base.NOM)))
refuse("adresse hors des releases officielles", lambda: base.controler(dict(info, url="https://exemple.org/" + base.NOM)))
refuse("sans signature", lambda: base.controler({k: v for k, v in info.items() if k != "signature"}))
signature.enabled = lambda: False
refuse("vérification de signature inactive : rien n'est accepté", lambda: base.controler(dict(info)))
signature.enabled = lambda: True

check("hors Windows installé : rien n'est proposé", base.verifier() == {"available": False})
base.version_base = lambda: "1.3.4"
fichiers = {base.DESCRIPTION_URL: json.dumps(info).encode(), info["url"]: exe}
maj.download = lambda url, step=None, limit=0: fichiers[url]
chemin = base.telecharger()
base.installee = lambda: True
def absent(url, step=None, limit=0):
    raise ValueError("Fichier de mise à jour introuvable (erreur 404)")
garde_download, maj.download = maj.download, absent
check("aucun installateur publié : rien à proposer, pas d'erreur", base.verifier() == {"available": False})
maj.download = garde_download
check("installateur écrit dans le dossier de données", open(chemin, "rb").read() == exe and chemin.startswith(os.environ["MINILAB_DATA"]))
os.remove(chemin); fichiers[info["url"]] = exe + b"piege"
refuse("fichier différent de celui signé", base.telecharger)
check("rien n'est resté sur le disque", not os.path.exists(chemin))
base.version_base = lambda: "9.0.0"
refuse("pas de retour en arrière ni de réinstallation", base.telecharger)
maj.GHOST = True
import importlib; importlib.reload(maj); maj.GHOST = True
refuse("mode fantôme : aucune connexion", lambda: maj.download(base.DESCRIPTION_URL))
print(f"{len(bad)} échec(s)" if bad else "base : tout est bon"); sys.exit(1 if bad else 0)
