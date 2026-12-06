"""Documentation : chaque fonction a sa fiche, chaque exemple s'exécute, les résultats affichés sont à jour."""
import os
import subprocess
import sys
import tempfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
from minilab.interpreteur import Interpreter  # noqa: E402
from minilab.fonctions import BUILTINS  # noqa: E402
from minilab.fiches import FUNCTIONS, LANGUAGE_HELP  # noqa: E402

problems = [f"sans fiche : {n}" for n in BUILTINS if n not in FUNCTIONS and n not in LANGUAGE_HELP]
problems += [f"fiche sans fonction : {n}" for n in FUNCTIONS if n not in BUILTINS]
for table in (FUNCTIONS, LANGUAGE_HELP):
    for name, f in table.items():
        for code in f.get("examples", [f["example"]]) + [c for c, _, _ in f.get("guide", {}).get("pas", [])]:
            if not code or name in ("doc", "edit", "input"):
                continue
            out = []
            it = Interpreter(write=out.append, read=lambda p: "o")
            it.cwd = tempfile.mkdtemp()
            it.on_clc = lambda: None
            try:
                it.run(code)
                it.figures.render()
                it.figures.close("all")
            except Exception as e:
                problems.append(f"exemple en échec : {name} | {code} → {getattr(e, 'message', e)}")
check = subprocess.run([sys.executable, os.path.join(RACINE, "outils", "generer_sorties.py"), "--verifier"], capture_output=True, text=True)
if check.returncode:
    problems.append("sorties.py n'est plus à jour (python3 outils/generer_sorties.py)")
print("\n".join(problems) or f"documentation : {len(FUNCTIONS)} fiches, tout est bon")
sys.exit(1 if problems else 0)
