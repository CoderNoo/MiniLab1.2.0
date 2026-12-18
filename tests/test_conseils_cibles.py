"""Conseils d'erreur : ciblés (ligne, variables, dossier) et jamais vides, même pour une erreur imprévue."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.interpreteur import Interpreter
from minilab.analyse import MError
from minilab.ciblage import conseil, SECOURS
bad = []
def check(n, ok):
    print(("OK    " if ok else "ECHEC ") + n)
    if not ok: bad.append(n)
def tip(code):
    it = Interpreter(write=lambda s: None, read=lambda p: ""); it.cwd = tempfile.mkdtemp()
    try:
        it.run(code)
    except MError as e:
        return conseil(e.message, code=code, line=e.line, variables=it.base.vars, noms_connus=set(it.builtins), cwd=it.cwd)
    return None
check("indice 0 dans une boucle for", "commence à 0" in tip("x=[1 2 3]; for k=0:2, x(k), end"))
check("indice décimal", "entier" in tip("x=[1 2 3]; x(1.5)"))
check("hors limites : nomme la variable et sa taille", "« x » mesure 1x3" in tip("x=[1 2 3];\ny=x(4)"))
check("tailles : nomme les deux variables", "a » est 1x3" in tip("a=[1 2 3]; b=[1 2];\na+b") and "b » est 1x2" in tip("a=[1 2 3]; b=[1 2];\na+b"))
check("ligne contre colonne : conseille la transposée", "transposez" in tip("a=ones(2,3); b=ones(3,2);\na+b").lower())
check("produit de deux vecteurs", "dot" in tip("a=[1 2 3]; b=[1 2 3];\na*b"))
check("nom défini plus bas", "définie à la ligne 2" in tip("y = zz + 1;\nzz = 3;"))
check("erreur de casse", "majuscules" in tip("Xx=1; xx+1"))
check("champ de structure proche", "alpha" in tip("s.alpha=1; s.beta=2;\ns.alfa"))
check("accolades sur un nombre : donne le type", "double" in tip("x=1;\nx{1}"))
check("fichier introuvable : propose les voisins", "Fichiers de ce type" in (lambda d: (open(d + "/a.mat", "w").close(), conseil("load : fichier introuvable : " + d + "/b.mat"))[1])(tempfile.mkdtemp()))
check("ligne incomplète", "opérateur" in tip("b = 1 +"))
check("erreur inconnue : conseil de secours non vide", conseil("Message jamais vu auparavant.") == SECOURS)
check("aucun conseil n'est vide", all(conseil(m) for m in ["", "x", "Erreur étrange 42", "Indice invalide (abc)"]))
check("une règle qui plante n'empêche pas le conseil", bool(conseil("L'indice 5 dépasse les limites du tableau (taille 3).", variables={"x": object()}, source="x(5)")))
check("mode examen : aucun nom ni suggestion dans le conseil", "Xx" not in conseil("Fonction ou variable « xx » non reconnue.", variables={"Xx": 1}, noms_connus={"sin"}, examen=True) and "Vouliez" not in conseil("Fonction ou variable « sinn » non reconnue.", noms_connus={"sin"}, examen=True))
sys.exit(1 if bad else 0)
