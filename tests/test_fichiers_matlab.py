"""Fichiers .m venus de Matlab (UTF-8, UTF-8 avec BOM, cp1252 de Windows, fins de ligne CRLF ou CR) : MiniLab doit les lire et les exécuter sans différence."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.interpreteur import Interpreter
from minilab.serveur import read_text
d = tempfile.mkdtemp(); bad = []
def check(n, ok):
    print(("OK    " if ok else "ECHEC ") + n)
    if not ok: bad.append(n)
SRC = "function r = aire(x)\n% Aire d'un carré : côté élevé au carré\nr = x^2; % été\nend\n"
def ecrire(nom, data): open(os.path.join(d, nom), "wb").write(data)
for nom, enc, nl in (("a_utf8.m", "utf-8", "\n"), ("a_bom.m", "utf-8-sig", "\n"), ("a_cp1252.m", "cp1252", "\n"), ("a_crlf.m", "utf-8", "\r\n"), ("a_cr.m", "utf-8", "\r")):
    ecrire(nom, SRC.replace("\n", nl).encode(enc))
    f = nom[:-2]
    out = []; it = Interpreter(write=out.append, read=lambda p: "o"); it.cwd = d; it.on_clc = lambda: None
    try:
        # le nom de la fonction doit être celui du fichier
        ecrire(nom, SRC.replace("aire", f).replace("\n", nl).encode(enc))
        it.run(f"fprintf('%d', {f}(3));")
        check(f"{nom} : la fonction s'exécute (résultat 9)", "".join(out) == "9")
    except Exception as e:
        check(f"{nom} : la fonction s'exécute ({getattr(e, 'message', e)})", False)
    texte = read_text(os.path.join(d, nom))
    check(f"{nom} : l'éditeur lit les accents sans les abîmer", "côté" in texte and "été" in texte)
sys.exit(1 if bad else 0)
