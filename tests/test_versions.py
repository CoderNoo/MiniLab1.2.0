"""Anciennes versions : chaque enregistrement garde la précédente (10 au plus), sans jamais bloquer l'enregistrement."""
import os, sys, tempfile
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab import donnees, serveur
bad = []
def check(name, ok):
    print(("OK    " if ok else "ECHEC ") + name)
    if not ok: bad.append(name)
work = tempfile.mkdtemp(); path = os.path.join(work, "essai.m")
s = serveur.Session(work)
s.api("save", {"path": path, "content": "x=1;"})
check("première écriture : rien à garder", s.api("versions", {"path": path})["versions"] == [])
for k in range(2, 16):
    s.api("save", {"path": path, "content": f"x={k};"})
v = s.api("versions", {"path": path})["versions"]
check("10 versions au plus", len(v) == 10)
check("version la plus récente = x=14;", s.api("version_read", {"path": path, "id": v[0]["id"]})["content"] == "x=14;")
check("fichier actuel intact", open(path).read() == "x=15;")
s.api("save", {"path": path, "content": "x=15;"})
check("contenu identique : pas de doublon", len(s.api("versions", {"path": path})["versions"]) == 10)
for bad_id in ("../../etc/passwd", "x.m/../../..", "abc"):
    try: s.api("version_read", {"path": path, "id": bad_id}); ok = False
    except Exception: ok = True
    check(f"identifiant dangereux refusé : {bad_id}", ok)
other = os.path.join(work, "autre.m")
check("autre fichier : aucune version", s.api("versions", {"path": other})["versions"] == [])
print(f"{len(bad)} échec(s)" if bad else "versions : tout est bon"); sys.exit(1 if bad else 0)
