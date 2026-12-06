"""Mode fantôme : aucune connexion possible, langue automatique."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
from minilab import maj, donnees

maj.GHOST = True
for call in (lambda: maj.download("https://raw.githubusercontent.com/CoderNoo/MiniLab1.2.0/main/manifest.json"),):
    try:
        call(); raise SystemExit("le mode fantôme a laissé passer une connexion")
    except maj.GhostMode:
        pass
maj.GHOST = False
s = donnees.settings({"fantome": True})
assert s["fantome"] is True and donnees.settings()["fantome"] is True
assert donnees.settings({"fantome": False})["fantome"] is False
for var, expected in (("fr_FR.UTF-8", "fr"), ("en_US.UTF-8", "en"), ("de_DE", "en")):
    os.environ.pop("LC_ALL", None); os.environ.pop("LC_MESSAGES", None); os.environ.pop("LANGUAGE", None)
    os.environ["LANG"] = var
    if os.name != "nt":
        assert donnees.system_language() == expected, (var, donnees.system_language())
assert donnees.settings({"langue": "auto"})["langue_effective"] in ("fr", "en")
assert donnees.settings({"langue": "en"})["langue_effective"] == "en"
print("mode fantôme et langue automatique : OK")
