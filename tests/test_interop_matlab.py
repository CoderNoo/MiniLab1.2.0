"""Un fichier MiniLab doit passer dans Matlab : les syntaxes réservées à Octave sont signalées."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.conseils import matlab_incompatible
bad = []
def check(n, ok):
    print(("OK    " if ok else "ECHEC ") + n)
    if not ok: bad.append(n)
def lignes(code): return sorted({p["line"] for p in matlab_incompatible(code)})
check("code Matlab valide : aucun avis", lignes("x = [1 2 3]';\ns = 'a#b != c'; % ok (x)(y)\nfprintf('%d\\n', x(2));\nif x(1) ~= 2, disp(\"a\"), end\n") == [])
check("# commentaire", lignes("x = 1; # note\n") == [1])
check("!= et printf et endif", lignes("if x != 2, printf('a'); endif\n") == [1])
check("++ et +=", lignes("i++;\nk += 2;\n") == [1, 2])
check("indexation en chaîne", lignes("v = magic(4)(2);\n") == [1])
check("# ou != dans un texte ignoré", lignes("disp('a # b != c')\n") == [])
sys.exit(1 if bad else 0)
