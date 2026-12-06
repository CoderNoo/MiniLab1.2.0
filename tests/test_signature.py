"""Signature des mises à jour :  python tests/test_signature.py"""
import hashlib
import http.server
import io
import json
import os
import sys
import tempfile
import threading
import zipfile

sys.dont_write_bytecode = True
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab import donnees, maj, signature as sg  # noqa: E402

fails = []


def check(cond, label):
    print(("OK    " if cond else "ÉCHEC ") + label)
    if not cond:
        fails.append(label)


def raises(fn, text=""):
    try:
        fn()
    except ValueError as e:
        return text in str(e)
    return False


seed = lambda n: hashlib.sha256(b"test-" + n).digest()
KEY_MAIN, KEY_SPARE, KEY_NEW, KEY_EVIL = (seed(n) for n in (b"main", b"spare", b"new", b"evil"))
sg.CLE_SIGNATURE, sg.CLE_SECOURS = sg.public_key(KEY_MAIN).hex(), sg.public_key(KEY_SPARE).hex()


def manifest(version="9.9.9", url="MiniLab_maj_9.9.9.zip", sha="ab" * 32, key=KEY_MAIN):
    return {"version": version, "url": url, "sha256": sha,
            "signature": sg.sign(key, sg.update_message(version, url, sha)).hex()}


check(sg.enabled(), "signature activée quand les deux clés sont connues")
sg.check_manifest(manifest()); check(True, "mise à jour signée acceptée")
m = manifest(); del m["signature"]
check(raises(lambda: sg.check_manifest(m), "n'est pas signée"), "mise à jour sans signature refusée")
check(raises(lambda: sg.check_manifest(manifest(key=KEY_EVIL)), "n'est pas signée"), "signature d'une autre clé refusée")
for field, value in (("version", "9.9.8"), ("url", "https://autre/x.zip"), ("sha256", "cd" * 32)):
    m = manifest(); m[field] = value
    check(raises(lambda: sg.check_manifest(m), "n'est pas signée"), f"{field} modifié : refusé")
m = manifest(); m["signature"] = "00" * 64
check(raises(lambda: sg.check_manifest(m)), "signature invalide refusée")
m = manifest(); m["notes"] = "texte quelconque"; sg.check_manifest(m); check(True, "les notes affichées ne changent pas la validité")

# remplacement de la clé de signature par la clé de secours
new_pub = sg.public_key(KEY_NEW).hex()
rot = lambda serial, key=KEY_SPARE: {"key": new_pub, "serial": serial, "signature": sg.sign(key, sg.rotation_message(new_pub, serial)).hex()}
m = manifest(key=KEY_NEW); m["rotation"] = rot(1, key=KEY_MAIN)
check(raises(lambda: sg.check_manifest(m)), "remplacement signé par la clé ordinaire refusé")
m = manifest(key=KEY_NEW); m["rotation"] = rot(1)
sg.check_manifest(m); check(True, "remplacement signé par la clé de secours accepté")
check(raises(lambda: sg.check_manifest(manifest(key=KEY_MAIN))), "l'ancienne clé de signature n'est plus acceptée")
sg.check_manifest(manifest(key=KEY_NEW)); check(True, "la nouvelle clé reste acceptée sans l'annonce")
old = manifest(key=KEY_MAIN); old["rotation"] = rot(1)
back = {"key": sg.public_key(KEY_MAIN).hex(), "serial": 1}
back["signature"] = sg.sign(KEY_SPARE, sg.rotation_message(back["key"], 1)).hex()
m = manifest(key=KEY_MAIN); m["rotation"] = back
check(raises(lambda: sg.check_manifest(m)), "rejeu d'une ancienne annonce (même numéro) ignoré")
back["serial"] = 2; back["signature"] = sg.sign(KEY_SPARE, sg.rotation_message(back["key"], 2)).hex()
sg.check_manifest(m); check(True, "annonce plus récente (numéro 2) acceptée : retour possible à une autre clé")

# adresse de repli
m = manifest(key=KEY_MAIN)
url = "https://exemple.org/MiniLab/manifest.json"
m["repli"] = {"url": url, "signature": sg.sign(KEY_MAIN, sg.mirror_message(url)).hex()}
sg.check_manifest(m); check(sg.mirror() is None, "adresse de repli signée par la clé ordinaire ignorée")
m["repli"]["signature"] = sg.sign(KEY_SPARE, sg.mirror_message(url)).hex(); sg.check_manifest(m)
check(sg.mirror() == url, "adresse de repli signée par la clé de secours retenue")
m["repli"] = {"url": "http://exemple.org/m.json", "signature": sg.sign(KEY_SPARE, sg.mirror_message("http://exemple.org/m.json")).hex()}
sg.check_manifest(m); check(sg.mirror() == url, "adresse de repli sans https ignorée")

# de bout en bout : installation en ligne depuis un serveur local
donnees.save("cles.json", {})
root = tempfile.mkdtemp()
version = "99.0.0"
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z:
    z.writestr("version.json", json.dumps({"version": version}))
    for n in ("minilab/serveur.py", "minilab/__init__.py", "ui/index.html", "ui/app.js"):
        z.writestr(n, "x = 1\n" if n.endswith(".py") else "")
data = buf.getvalue()
open(os.path.join(root, "m.zip"), "wb").write(data)
sha = hashlib.sha256(data).hexdigest()
handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=root, **k)
handler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}"


def publish(info):
    open(os.path.join(root, "manifest.json"), "w").write(json.dumps(info))


publish({"version": version, "url": "m.zip", "sha256": sha})
check(raises(lambda: maj.install_online(base + "/manifest.json"), "n'est pas signée"), "installation en ligne sans signature refusée")
check(not os.path.exists(os.path.join(donnees.folder(), "maj", version)), "rien n'est installé après un refus")
publish({"version": version, "url": "m.zip", "sha256": sha,
         "signature": sg.sign(KEY_MAIN, sg.update_message(version, "m.zip", sha)).hex()})
check(maj.install_online(base + "/manifest.json") == version, "installation en ligne signée réussie")
srv.shutdown()
print("\n".join(fails) or "signature : tout est bon")
sys.exit(1 if fails else 0)
