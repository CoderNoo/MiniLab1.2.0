"""Un script venu d'ailleurs demande l'accord avant d'écrire hors de son dossier ; les vôtres ne demandent rien."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
from minilab.interpreteur import Interpreter
from minilab import confiance

racine = tempfile.mkdtemp()
dossier, dehors = os.path.join(racine, "recu"), os.path.join(racine, "ailleurs")
os.makedirs(dossier); os.makedirs(dehors)
cible = os.path.join(dehors, "x.csv")
bad, questions = [], []

def session(reponse):
    def lire(q):
        questions.append(q)
        return reponse
    out = []
    it = Interpreter(write=out.append, read=lire)
    it.cwd = dossier
    return it, out

def essai(code, reponse, filename=None):
    it, out = session(reponse)
    try:
        it.run(code, filename)
    except Exception as e:
        out.append(str(getattr(e, "message", e)))
    return "".join(out)

def attendre(nom, ok):
    if not ok:
        bad.append(nom)

code = f"writematrix([1 2], '{cible}')\n"
recu = os.path.join(dossier, "recu.m")
open(recu, "w").write(code)

sortie = essai("recu", "n")                      # appelé depuis la fenêtre de commande
attendre("refus bloque", "refusée" in sortie and not os.path.exists(cible) and "n'a pas été écrit ici" in questions[-1])
sortie = essai(code, "n", recu)                  # bouton Exécuter
attendre("bouton Exécuter surveillé", "refusée" in sortie and not os.path.exists(cible))
open(os.path.join(dossier, "f.m"), "w").write(f"function f()\nwritematrix(1, '{cible}')\nend\n")
attendre("fonction d'un fichier reçu", "refusée" in essai("f()", "n") and not os.path.exists(cible))
avant = len(questions)
essai("writematrix(1, 'dedans.csv')", "n", recu)
open(os.path.join(dossier, "local.m"), "w").write("writematrix(1, 'local.csv')\n")
essai("local", "n")
attendre("écrire dans son dossier ne demande rien", len(questions) == avant and os.path.exists(os.path.join(dossier, "local.csv")))
avant = len(questions)
essai(code, "n")                                 # tapé par l'utilisateur
attendre("commande tapée : aucune question", len(questions) == avant and os.path.exists(cible))
os.remove(cible)
essai("recu", "o")
attendre("accord : le script écrit", os.path.exists(cible) and confiance.autorise(code))
os.remove(cible)
avant = len(questions)
essai("recu", "n")
attendre("accord gardé", len(questions) == avant and os.path.exists(cible))

print("\n".join(bad) or "scripts venus d'ailleurs : tout est bon")
sys.exit(1 if bad else 0)
