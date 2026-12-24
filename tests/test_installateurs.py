"""Les installateurs déjà distribués (construits en 1.3.0) n'embarquent pas scipy.stats ni d'autres gros modules :
MiniLab doit se charger entièrement sans eux, sinon la mise à jour serait refusée sur ces copies."""
import importlib.abc
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ABSENTS = ("scipy.stats", "scipy.signal", "pandas", "sympy")


class Bloque(importlib.abc.MetaPathFinder):
    def find_spec(self, nom, chemin, cible=None):
        if nom.startswith(ABSENTS):
            raise ImportError("absent des installateurs : " + nom)


sys.meta_path.insert(0, Bloque())
from minilab import serveur  # noqa: E402,F401
from minilab.interpreteur import Interpreter  # noqa: E402

out = []
Interpreter(write=out.append).run("disp(normcdf(0)); p = anova1([1 2; 2 4; 3 6]); [h, q] = ttest([1 2 3]); disp(tinv(0.975, 10))")
print("".join(out).strip() and "chargement sans les modules absents : OK")
