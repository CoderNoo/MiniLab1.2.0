"""Contrôle d'intégrité : liste d'empreintes dans la mise à jour, détection des fichiers abîmés, refus d'une archive incohérente."""
import io, json, os, shutil, sys, tempfile, zipfile
RACINE = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, RACINE)
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
from minilab import integrite, maj

d = tempfile.mkdtemp()
for f in ("minilab", "ui"):
    shutil.copytree(os.path.join(RACINE, f), os.path.join(d, f), ignore=shutil.ignore_patterns("__pycache__"))
info = json.load(open(os.path.join(RACINE, "version.json"), encoding="utf-8"))
info["version"] = "99.1.0"
info["fichiers"] = integrite.file_list(d)
json.dump(info, open(os.path.join(d, "version.json"), "w", encoding="utf-8"))
r = integrite.verify(d)
assert r["available"] and not r["damaged"] and not r["missing"] and not r["extra"], r
open(os.path.join(d, "ui", "app.js"), "a").write("//")
os.remove(os.path.join(d, "ui", "style.css"))
open(os.path.join(d, "ui", "intrus.js"), "w").write("1")
r = integrite.verify(d)
assert r["damaged"] == ["ui/app.js"] and r["missing"] == ["ui/style.css"] and r["extra"] == ["ui/intrus.js"], r
assert integrite.verify(tempfile.mkdtemp())["available"] is False


def archive(wrong=False):
    buffer = io.BytesIO()
    fresh = {**info, "fichiers": integrite.file_list(RACINE)}
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr("version.json", json.dumps(fresh))
        for name in fresh["fichiers"]:
            z.write(os.path.join(RACINE, name), name)
        if wrong:
            z.writestr("ui/app.js", open(os.path.join(RACINE, "ui/app.js")).read() + "\n// modifié")
    return buffer.getvalue()


assert maj.install(archive(), "99.1.0") == "99.1.0"
assert "contenu" in maj.PROGRESS["notes"] and "empreintes de chaque fichier" in maj.PROGRESS["notes"]["contenu"]
try:
    maj.install(archive(wrong=True), "99.1.0")
    raise SystemExit("archive incohérente acceptée")
except ValueError as e:
    assert "empreintes" in str(e)
print("intégrité : OK")
