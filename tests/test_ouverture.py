"""Ouverture des fichiers .m : modes même fenêtre / nouvelle fenêtre / demander, icône dédiée, seconde fenêtre."""
import os, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
from PIL import Image
from minilab import serveur, donnees

# icône des fichiers .m : ffichier ICO multi-tailles, différent de l'icône de l'application
ui = os.path.join(os.path.dirname(__file__), "..", "ui")
ico = Image.open(os.path.join(ui, "fichier_m.ico"))
assert {16, 32, 48, 256} <= {s[0] for s in ico.info["sizes"]}, ico.info["sizes"]
assert open(os.path.join(ui, "fichier_m.ico"), "rb").read() != open(os.path.join(ui, "icone.ico"), "rb").read()
assert serveur.file_icon().endswith("fichier_m.ico")

# réglage
assert donnees.settings()["ouverture"] == "meme"
assert donnees.settings({"ouverture": "nouvelle"})["ouverture"] == "nouvelle"
assert donnees.settings({"ouverture": "n'importe quoi"})["ouverture"] == "meme"

s = serveur.Session(tempfile.mkdtemp())
spawned = []
serveur.spawn_window = lambda files: spawned.append(files)
f = os.path.join(tempfile.mkdtemp(), "essai.m"); open(f, "w").write("x=1\n")

s.settings = donnees.settings({"ouverture": "meme"})
s.activity["last"] = time.monotonic()
r = s.api("openfiles", {"files": [f]})
assert r["alive"] and s.files_to_open == [f] and not spawned
s.files_to_open = []
s.activity["last"] = time.monotonic() - 600          # aucune fenêtre ouverte : le lanceur doit en ouvrir une
assert s.api("openfiles", {"files": [f]})["alive"] is False and s.files_to_open == [f]
s.files_to_open = []

s.settings = donnees.settings({"ouverture": "nouvelle"})
s.activity["last"] = time.monotonic() - 600          # pas de fenêtre ouverte : pas de fenêtre « de plus », le lanceur ouvre la principale
assert not s.api("openfiles", {"files": [f]})["alive"] and spawned == [] and s.files_to_open == [f]
s.files_to_open = []
s.activity["last"] = time.monotonic()                # une fenêtre est ouverte : nouvelle fenêtre
assert s.api("openfiles", {"files": [f]})["alive"] and spawned == [[f]] and s.files_to_open == []

s.settings = donnees.settings({"ouverture": "demander"})
s.activity["last"] = time.monotonic()
n = s.total(); s.api("openfiles", {"files": [f]})
assert any(e.get("type") == "askopen" and e["files"] == [f] for e in s.events[n:]) and not s.files_to_open
s.api("newwindow", {"files": [f]}); assert spawned[-1] == [f]

# fenêtre supplémentaire : ne touche pas à la séance de la fenêtre principale
donnees.save("seance.json", {"tabs": ["principal"]})
s.secondary = True
s.api("session", {"session": {"tabs": ["autre"]}})
assert donnees.load("seance.json", None) == {"tabs": ["principal"]}
assert s.api("init", {})["session"] is None
print("ouverture des fichiers .m : OK")
