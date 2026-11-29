
import os as _os

# calcul matriciel : deux fils suffisent pour des exercices et ménagent la mémoire et le processeur
for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    _os.environ.setdefault(_name, "2")

from . import garde as _garde

_garde.start()      # compte les démarrages d'une version venue d'une mise à jour
try:
    from . import serveur as _serveur   # tout le programme doit se charger
except Exception:
    _garde.reject()                     # sinon la version est notée comme abandonnée
    raise
