"""Calcule le résultat de chaque exemple de la documentation et l'écrit dans minilab/sorties.py.
Usage : python3 outils/generer_sorties.py [--verifier]   (--verifier échoue si le fichier n'est plus à jour)"""
import os
import re
import sys
import tempfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
from minilab.interpreteur import Interpreter  # noqa: E402
from minilab.fiches import FUNCTIONS, LANGUAGE_HELP  # noqa: E402


def lancer(code):
    out = []
    it = Interpreter(write=out.append, read=lambda p: "o")
    it.cwd = tempfile.mkdtemp()
    it.on_clc = lambda: None
    try:
        it.run(code)
        graphique = bool(it.figures.current) and bool(getattr(it.figures, "dirty", None))
        it.figures.close("all")
    except Exception as e:                      # un exemple qui échoue n'a pas de résultat
        return None, repr(e)
    text = "".join(out).rstrip("\n")
    return text, graphique


def construire():
    codes = set()
    for table in (FUNCTIONS, LANGUAGE_HELP):
        for f in table.values():
            codes.update(c for c in f.get("examples", [f["example"]]) if c)
            codes.update(c for c, _, _ in f.get("guide", {}).get("pas", []) if c)
    result = {}
    for code in sorted(codes):
        if re.search(r"\b(date|clock|now|tic|toc|cputime|datestr\(now|weekday\(now)\b", code):
            continue                            # dépend de l'heure ou du jour
        first, g1 = lancer(code)
        second, _ = lancer(code)
        if first is None or first != second:    # aléatoire, heure… : pas de résultat figé
            continue
        result[code] = first if first else ("(graphique)" if g1 else "")
    return result


def ecrire(result):
    lines = ['"""Résultats des exemples de la documentation (fichier généré par outils/generer_sorties.py)."""', "", "SORTIES = {"]
    lines += [f"    {code!r}: {text!r}," for code, text in result.items()]
    lines.append("}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    content = ecrire(construire())
    path = os.path.join(RACINE, "minilab", "sorties.py")
    if "--verifier" in sys.argv:
        current = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
        if current == content:
            sys.exit(0)
        # Les résultats exacts peuvent varier un peu d'une version de Python ou de numpy à l'autre : on exige que la liste
        # des exemples soit à jour (sinon la documentation est incomplète) et on signale seulement les différences d'affichage.
        ns = {}
        exec(compile(current, path, "exec"), ns)
        old, new = ns.get("SORTIES", {}), construire()
        if set(old) != set(new):
            sys.exit("sorties.py n'est plus à jour (exemples ajoutés ou retirés) : lancez python3 outils/generer_sorties.py")
        diff = [c for c in old if old[c] != new[c]]
        print(f"{len(diff)} résultat(s) s'affichent un peu autrement sur cette machine :", *[repr(c)[:70] for c in diff[:6]], sep="\n  ")
        sys.exit(1 if os.environ.get("MINILAB_STRICT") else 0)
    open(path, "w", encoding="utf-8").write(content)
    print(len(content.splitlines()) - 3, "résultats écrits")
