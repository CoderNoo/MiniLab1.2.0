"""Compare MiniLab à la sortie de Matlab (fichier produit par reference_matlab.m).
Usage : python3 outils/comparer_matlab.py reference_matlab_sortie.txt [--tout]
Affiche, pour chaque cas, la sortie de Matlab et celle de MiniLab quand elles diffèrent."""
import os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter


def lire(chemin):
    texte = open(chemin, encoding="utf-8-sig").read().replace("\r\n", "\n")
    blocs = re.split(r"^@@@ ", texte, flags=re.M)[1:]
    cas = {}
    for b in blocs:
        tete, _, corps = b.partition("\n")
        m = re.match(r"(\d+) \| (.*)", tete)
        if m:
            cas[int(m.group(1))] = (m.group(2), corps[:-1] if corps.endswith("\n") else corps)
    return cas


def minilab(code):
    out = []
    it = Interpreter(write=out.append, read=lambda p: "o")
    it.cwd = tempfile.mkdtemp(); it.on_clc = lambda: None
    try:
        it.run(code.replace(" ;; ", "\n"))
    except Exception as e:
        out.append("ERREUR: " + str(getattr(e, "message", e)) + "\n")
    return "".join(out)


def norme(t):
    return t.replace("\r", "").rstrip("\n")


def main():
    chemin = sys.argv[1]; tout = "--tout" in sys.argv
    ecarts = 0; total = 0
    for k, (code, attendu) in sorted(lire(chemin).items()):
        total += 1
        obtenu = minilab(code)
        if norme(attendu) == norme(obtenu) or (attendu.startswith("ERREUR") and obtenu.startswith("ERREUR")):
            continue
        ecarts += 1
        print(f"--- cas {k} : {code}\n  Matlab  : {attendu!r}\n  MiniLab : {obtenu!r}")
    print(f"\n{total} cas comparés, {ecarts} écart(s).")
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.exit(main())
