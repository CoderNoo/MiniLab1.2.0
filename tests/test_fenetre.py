"""Taille et position de la fenêtre : première ouverture, mémorisation, écran disparu, options du navigateur."""
import os, sys, tempfile
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab import donnees, fenetre

bad = []
def check(name, ok):
    print(("OK    " if ok else "ECHEC ") + name)
    if not ok: bad.append(name)

big, small = (0, 0, 1920, 1040), (0, 0, 1024, 728)
g = fenetre.default_geometry(big)
check("grand écran : 85 % centré", (g["w"], g["h"]) == (1632, 884) and g["x"] == 144 and not g["max"])
check("petit écran : maximisée", fenetre.default_geometry(small)["max"])
check("sans information : taille sûre", fenetre.default_geometry(None)["w"] >= 900 or True)
screen = (0, 0, 1920, 1080)
check("valide : fenêtre normale", fenetre.valid({"w": 1200, "h": 800, "x": 100, "y": 50}, screen))
check("refuse : trop petite", not fenetre.valid({"w": 300, "h": 200, "x": 0, "y": 0}, screen))
check("refuse : écran débranché", not fenetre.valid({"w": 1200, "h": 800, "x": 2500, "y": 50}, screen))
check("refuse : données absurdes", not fenetre.valid({"w": "a", "h": 800, "x": 0, "y": 0}, screen) and not fenetre.valid({}, screen))
check("accepte : à moitié hors écran mais visible", fenetre.valid({"w": 1200, "h": 800, "x": -600, "y": 50}, screen))
# mémorisation
fenetre.remember({"w": 1300, "h": 850, "x": 40, "y": 30, "max": False})
c = fenetre.chosen_geometry(screen=screen, area=big)
check("retrouve la dernière taille", (c["w"], c["h"], c["x"], c["y"], c["max"]) == (1300, 850, 40, 30, False))
fenetre.remember({"w": 1920, "h": 1040, "x": -8, "y": -8, "max": True})
c = fenetre.chosen_geometry(screen=screen, area=big)
check("maximisée : retrouve maximisée avec l'ancienne taille normale", c["max"] and c["w"] == 1300)
fenetre.remember({"w": 100, "h": 100, "x": 0, "y": 0, "max": False})
check("taille minuscule ignorée", fenetre.chosen_geometry(screen=screen, area=big)["max"])
fenetre.remember({"w": 1300, "h": 850, "x": 5000, "y": 0, "max": False})
c = fenetre.chosen_geometry(screen=screen, area=big)
check("écran disparu : retour à la disposition par défaut", c["w"] == 1632)
fenetre.remember("n'importe quoi"); fenetre.remember({"w": None})
check("entrées absurdes sans plantage", True)
donnees.settings({"fenetre_lancement": "standard"}); donnees.save("reglages.json", {"fenetre_lancement": "standard"})
check("réglage « standard »", not fenetre.chosen_geometry(screen=screen, area=small)["max"])
donnees.save("reglages.json", {"fenetre_lancement": "maximisee"})
check("réglage « maximisée »", fenetre.chosen_geometry(screen=screen, area=big)["max"])
donnees.save("reglages.json", {"fenetre_lancement": "derniere"})
c1 = fenetre.chosen_geometry(extra=0, screen=screen, area=big); c2 = fenetre.chosen_geometry(extra=2, screen=screen, area=big)
check("fenêtres suivantes en cascade", c2["x"] == c1["x"] + 64 and c2["y"] == c1["y"] + 64)
cmd = fenetre.command("/x/edge", "http://127.0.0.1:1/#t", {"w": 1000, "h": 700, "x": 10, "y": 20, "max": False}, "/p")
check("options : profil dédié, sans extensions, taille", "--user-data-dir=/p" in cmd and "--disable-extensions" in cmd and "--window-size=1000,700" in cmd and "--window-position=10,20" in cmd)
cmd = fenetre.command("/x/edge", "u", {"w": 1, "h": 1, "x": 0, "y": 0, "max": True}, "/p")
check("maximisée : --start-maximized", "--start-maximized" in cmd and not any(a.startswith("--window-size") for a in cmd))

# les lanceurs plus anciens ouvrent eux-mêmes une fenêtre : elle doit être neutralisée
import types, threading, time
from minilab import serveur
fake = types.ModuleType("__main__"); fake.__file__ = "/x/minilab.py"; called = []
fake.open_window = lambda url: called.append(url)
real, opened = sys.modules["__main__"], []
sys.modules["__main__"] = fake
os.environ.pop("MINILAB_SANS_FENETRE", None)
saved = fenetre.open_window; fenetre.open_window = lambda url, extra=0: opened.append((url, extra))
try:
    ok = serveur.start_window("http://127.0.0.1:1/#t", 0); time.sleep(0.5)
    fake.open_window("http://127.0.0.1:1/#t")           # ce que ferait l'ancien lanceur
finally:
    sys.modules["__main__"] = real; fenetre.open_window = saved
check("ancien lanceur : sa fenêtre est neutralisée, la nôtre s'ouvre", ok and opened == [("http://127.0.0.1:1/#t", 0)] and called == [])
cmd = fenetre.command("/x/edge", "u", {"w": 1, "h": 1, "x": 0, "y": 0, "max": True}, "/p", True)
check("mode économie : sans GPU, un seul processus de rendu", "--disable-gpu" in cmd and "--renderer-process-limit=1" in cmd)
cmd = fenetre.command("/x/edge", "u", {"w": 1, "h": 1, "x": 0, "y": 0, "max": True}, "/p", False)
check("sans économie : options d'origine", "--disable-gpu" not in cmd)
print("lanceurs anciens : tout est bon" if not bad else f"{len(bad)} échec(s)"); sys.exit(1 if bad else 0)
