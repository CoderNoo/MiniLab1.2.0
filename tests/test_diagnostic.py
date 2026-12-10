"""Diagnostic intégré : rapports lisibles, détection d'un fichier abîmé, aucun plantage, rien n'est modifié."""
import os, sys, tempfile
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, RACINE)
from minilab import diagnostic, donnees, maj
bad = []
def check(name, ok):
    print(("OK    " if ok else "ECHEC ") + name)
    if not ok: bad.append(name)
def levels(rows): return {r["label"][0]: r["level"] for r in rows}
rows = diagnostic.run(RACINE, maj.current(), {})
check("rapport complet (≥ 12 lignes)", len(rows) >= 12)
check("calcul et tracé d'essai réussis", levels(rows)["Calcul et tracé d'essai"] == "ok")
check("libellés français et anglais présents", all(len(r["label"]) == 2 and all(r["label"]) for r in rows))
check("anglais : détails traduits", "free" in "".join(r["detail"] for r in diagnostic.run(RACINE, maj.current(), {}, "en")))
open(os.path.join(donnees.folder(), "reglages.json"), "w").write("{pas du json")
check("réglages abîmés signalés", levels(diagnostic.run(RACINE, maj.current(), {}))["Paramètres"] == "bad")
check("réglages abîmés : non modifiés par le diagnostic", open(os.path.join(donnees.folder(), "reglages.json")).read() == "{pas du json")
check("réglages abîmés : MiniLab démarre quand même", donnees.settings()["theme"] in ("clair", "sombre"))
txt = diagnostic.as_text(rows)
check("texte copiable sans chemin personnel", os.path.expanduser("~") not in txt or os.path.expanduser("~") == "/")
print(f"{len(bad)} échec(s)" if bad else "diagnostic : tout est bon"); sys.exit(1 if bad else 0)
