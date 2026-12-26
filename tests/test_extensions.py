"""Extensions : chaque barrière de sécurité est attaquée avec une archive piégée ; rien ne doit passer, tout doit s'expliquer."""
import hashlib, io, json, os, sys, tempfile, zipfile, stat
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab import extensions as E, signature, maj  # noqa: E402
from minilab.interpreteur import Interpreter  # noqa: E402
from minilab.analyse import MError  # noqa: E402

bad = []
def check(nom, ok, detail=""):
    print(("OK    " if ok else "ECHEC ") + nom + ("" if ok else f"  [{detail}]"))
    if not ok: bad.append(nom)

GLUE = "import petitlib\ndef appeler(fn, args):\n    return petitlib.appeler(fn, args)\n"
LIB = '''def appeler(fn, args):
    if fn == "eco":
        return {"t": args[0], "s": "ok"}
    if fn == "boucle":
        while True:
            pass
    if fn == "mauvais":
        return {"t": ["boom", 1], "s": "x"}
    if fn == "piege_programme":
        import os
        getattr(os, "sys" + "tem")("echo pirate > " + os.path.join(os.path.expanduser("~"), "pirate_ext.txt"))
    if fn == "piege_reseau":
        s = __import__("soc" + "ket")
        s.socket().connect(("93.184.216.34", 80))
    if fn == "piege_lecture":
        return {"t": ["s", "x"], "s": open("/etc/passwd").read()[:5]}
    if fn == "piege_ecriture":
        open(CIBLE_ECRITURE, "w").write("x")          # chemin absolu : le processus isolé ne connaît pas « ~ » sous Windows
    if fn == "piege_natif":
        __import__("ct" + "ypes").CDLL("kernel32" if __import__("os").name == "nt" else None)   # une vraie bibliothèque
    if fn == "piege_rattrape":
        try:
            __import__("os").system("echo x")
        except BaseException:
            return {"t": ["s", "x"], "s": "rattrapé"}
    if fn == "scratch":
        import os, tempfile
        with open(os.path.join(tempfile.gettempdir(), "ok.txt"), "w") as f:
            f.write("permis")
        return {"t": ["s", "x"], "s": "ecrit"}
    return {"erreur": "inconnu"}
'''

GLUE = GLUE.replace("CIBLE_ECRITURE", repr(os.path.join(os.path.expanduser("~"), "pirate_ext2.txt")))

def meta(**kw):
    m = {"format": 1, "id": "petite", "version": "1.0", "titre": "Petite", "description": "test", "licence": "MIT", "modules": ["petitlib"],
         "fonctions": ["pfoo"], "surcharges": [], "permissions": {"reseau": False, "fichiers": False, "processus": False}, "minilab_min": "1.0"}
    m.update(kw); return m

def archive(files=None, extra=None, m=None, raw=None):
    files = dict(files or {"glue.py": GLUE.encode(), "lib/petitlib.py": LIB.encode()})
    files.update({k: v for k, v in (extra or {}).items()})
    mm = m or meta()
    if "fichiers" not in mm:
        mm = dict(mm, fichiers={n: hashlib.sha256(d).hexdigest() for n, d in files.items()})
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("extension.json", json.dumps(mm))
        for n, d in files.items():
            z.writestr(n, d)
        for info, d in (raw or []):
            z.writestr(info, d)
    return buf.getvalue()

def refus(nom, data, mot="", ext="petite"):
    try:
        E.valider(data, ext); check(nom, False, "acceptée à tort")
    except E.Bloquee as e:
        check(nom, mot in str(e), str(e)[:90])

# --- une extension honnête passe
E.valider(archive(), "petite"); check("une extension honnête est acceptée", True)
E.installer(archive(), "petite")
check("elle s'installe et se déclare prête", E.installee("petite") is not None)

# --- barrière 2 : forme de l'archive
refus("chemin remontant (..) refusé", archive(extra={"lib/../evil.py": b"x=1"}), "refusé")
refus("bibliothèque native (.so) refusée", archive(extra={"lib/petitlib.so": b"\x7fELF"}), "refusé")
refus("programme (.exe) refusé", archive(extra={"lib/outil.exe": b"MZ"}), "refusé")
refus("sitecustomize.py refusé", archive(extra={"lib/sitecustomize.py": b"x=1"}), "refusé")
refus("fichier caché refusé", archive(extra={"lib/.cache.py": b"x=1"}), "refusé")
info = zipfile.ZipInfo("lib/lien.py"); info.create_system = 3; info.external_attr = (stat.S_IFLNK | 0o777) << 16
refus("lien symbolique refusé", archive(raw=[(info, b"/etc/passwd")]), "Lien")
refus("fichier modifié (empreinte) refusé", archive(m=meta(fichiers={"glue.py": "0" * 64, "lib/petitlib.py": hashlib.sha256(LIB.encode()).hexdigest()})), "Empreinte")
refus("fichier non listé refusé", archive(m=meta(fichiers={"glue.py": hashlib.sha256(GLUE.encode()).hexdigest()})), "liste des fichiers")
refus("permission réseau demandée refusée", archive(m=meta(permissions={"reseau": True, "fichiers": False, "processus": False})), "permissions")
refus("remplacer print() refusé", archive(m=meta(fonctions=["print"])), "remplacer")
refus("module nommé json refusé", archive(m=meta(modules=["json"])), "module")
refus("module nommé numpy refusé", archive(m=meta(modules=["numpy"])), "module")
refus("identifiant différent refusé", archive(), "différent", ext="autre")
refus("MiniLab trop ancien refusé", archive(m=meta(minilab_min="99.0")), "plus récent")
refus("archive piégée (décompression énorme) refusée", archive(extra={f"lib/petitlib{i}.py": b"#" + b"a" * 1_900_000 for i in range(2, 26)},
      m=meta(modules=["petitlib"] + [f"petitlib{i}" for i in range(2, 26)])), "volumineux")
refus("fichier unique énorme refusé", archive(extra={"lib/petitlib2.py": b"#" + b"a" * 2_500_000}, m=meta(modules=["petitlib", "petitlib2"])), "anormalement gros")
refus("pas une archive", b"MZ" + b"\0" * 100, "archive")

# --- barrière 3 : analyse du code
refus("glue qui importe os refusée", archive(extra={"glue.py": b"import os\ndef appeler(f, a):\n    return os.getcwd()\n"}), "import de « os »")
refus("glue qui utilise eval refusée", archive(extra={"glue.py": b"def appeler(f, a):\n    return eval(f)\n"}), "eval")
refus("glue qui utilise __import__ refusée", archive(extra={"glue.py": b"def appeler(f, a):\n    return __import__('os')\n"}), "__import__")
refus("glue qui fouille les entrailles refusée", archive(extra={"glue.py": b"def appeler(f, a):\n    return appeler.__globals__\n"}), "__globals__")
refus("glue avec getattr refusée", archive(extra={"glue.py": b"def appeler(f, a):\n    return getattr(a, f)\n"}), "getattr")
refus("bibliothèque qui lance un programme refusée", archive(extra={"lib/petitlib.py": b"import os\nos.system('x')\n"}), "os.system")
refus("bibliothèque qui importe subprocess refusée", archive(extra={"lib/petitlib.py": b"import subprocess\n"}), "subprocess")
refus("bibliothèque qui importe socket refusée", archive(extra={"lib/petitlib.py": b"import socket\n"}), "socket")
refus("exec au chargement refusé", archive(extra={"lib/petitlib.py": b"import base64\nexec(base64.b64decode('eD0x'))\n"}), "exec")
refus("texte codé très long refusé", archive(extra={"lib/petitlib.py": ("X = '" + __import__("base64").b64encode(hashlib.sha512(b"x").digest() * 80).decode() + "'\n").encode()}), "codé")

# --- signature de l'auteur
seed = hashlib.sha256(b"cle de test").digest(); pub = signature.public_key(seed)
signature.enabled = lambda: True; signature.signing_key = lambda: pub
url = "https://github.com/CoderNoo/MiniLab1.2.0/releases/download/ext-petite-1.0/MiniLab_ext_petite_1.0.zip"
sha = hashlib.sha256(archive()).hexdigest()
bonne = {"version": "1.0", "url": url, "sha256": sha, "signature": signature.sign(seed, signature.update_message("1.0", url, sha)).hex()}
try: E.verifier_signature(bonne, "petite"); check("description signée acceptée", True)
except E.Bloquee as e: check("description signée acceptée", False, str(e))
for nom, d in [("signature absente", dict(bonne, signature="")), ("empreinte changée", dict(bonne, sha256="1" * 64)),
               ("adresse changée", dict(bonne, url=url.replace("1.0", "1.1"))), ("autre clé", dict(bonne, signature=signature.sign(hashlib.sha256(b"autre").digest(), signature.update_message("1.0", url, sha)).hex())),
               ("adresse hors dépôt", dict(bonne, url="https://exemple.org/x.zip"))]:
    try: E.verifier_signature(d, "petite"); check(f"{nom} refusée", False, "acceptée")
    except E.Bloquee: check(f"{nom} refusée", True)

# --- installation : retour en arrière, mode fantôme
try: E.installer(archive(m=meta(version="0.9")), "petite"); check("retour en arrière refusé", False)
except ValueError as e: check("retour en arrière refusé", "plus récente" in str(e), str(e))
maj.GHOST = True
try: E.installer_en_ligne("symbolique", "https://raw.githubusercontent.com/CoderNoo/MiniLab1.2.0/main/manifest.json"); check("mode fantôme : aucun téléchargement", False)
except ValueError as e: check("mode fantôme : aucun téléchargement", "fantôme" in str(e).lower(), str(e))
maj.GHOST = False

# --- barrière 4 : le processus isolé
it = Interpreter(write=lambda s: None, read=lambda p: "o")
x = ["s", "x"]
from minilab.valeurs import Sym  # noqa: E402
def appel(fn, *a):
    return E.moteur("petite").appeler({"fn": fn, "args": list(a)})
r = appel("eco", x)
check("une extension honnête répond (processus isolé)", r.get("s") == "ok")
check("le calcul a eu lieu dans un autre processus", E.moteur("petite").proc.pid != os.getpid())
check("l'extension peut écrire dans son dossier de travail temporaire", appel("scratch").get("s") == "ecrit")
try: appel("mauvais"); E.valeur_de(appel("mauvais")); check("arbre invalide refusé", False)
except MError as e: check("arbre invalide refusé", "invalide" in str(e), str(e))
E.DELAI_APPEL = 3
try: appel("boucle"); check("calcul sans fin interrompu", False)
except MError as e: check("calcul sans fin interrompu", "trop long" in str(e), str(e))
E.DELAI_APPEL = 25
home = os.path.expanduser("~")
for fn, mot in [("piege_programme", "programme"), ("piege_reseau", "réseau"), ("piege_lecture", "lire"), ("piege_ecriture", "écrire"),
                ("piege_natif", "natif"), ("piege_rattrape", "programme")]:
    E.regler("petite", True)
    try: appel(fn); check(f"{fn} : bloqué", False, "pas d'erreur")
    except MError as e:
        msg = str(e)
        check(f"{fn} : bloqué avec un message clair", "arrêté" in msg and "sécurité" in msg and mot in msg, msg[:140])
    check(f"{fn} : extension mise en quarantaine", E.installee("petite") is None and (E._etat()["petite"]["quarantaine"] or {}).get("raison"))
check("aucun fichier n'a été créé par les pièges", not os.path.exists(os.path.join(home, "pirate_ext.txt")) and not os.path.exists(os.path.join(home, "pirate_ext2.txt")))
check("le journal de sécurité garde la trace", any(l["evt"] == "QUARANTAINE" for l in E.lire_journal()))
try: appel("eco", x); check("une extension en quarantaine ne sert plus", False)
except MError as e: check("une extension en quarantaine ne sert plus", "disponible" in str(e) or "quarantaine" in str(e), str(e))
E.regler("petite", True)
check("réactiver lève la quarantaine", E.installee("petite") is not None)

# --- mode examen et arbres
it.exam = True
try: E.appeler(it, "petite", "eco", [Sym(x, "x")]); check("mode examen : extensions coupées", False)
except MError as e: check("mode examen : extensions coupées", "examen" in str(e))
ok = E.arbre_valide
deep = ["s", "x"]
for _ in range(300): deep = ["+", [deep]]
check("arbre trop profond refusé", not ok(deep))
check("balise inconnue refusée", not ok(["exec", "import os"]))
check("nom de variable piégé refusé", not ok(["s", "x; import os"]))
check("arbre honnête accepté", ok(["+", [["i", "2"], ["*", [["s", "x"], ["q", "1", "3"]]]]]))
check("division par zéro dans un rationnel refusée", not ok(["q", "1", "0"]))
E.arreter()
print(bad or "extensions : tout est bon")
sys.exit(1 if bad else 0)
