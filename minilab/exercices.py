"""Exercices guidés : énoncé, départ, correction automatique.
Chaque exercice est exécuté dans un interpréteur neuf ; la sortie attendue est comparée aux variables, aux appels de fonction ou au texte affiché."""
import threading

import numpy as np

from .interpreteur import Interpreter
from .valeurs import Char, Cell, numeric, display

# (id, niveau, (titre fr, titre en), (énoncé fr, énoncé en), (indice fr, indice en), code de départ, contrôle)
# contrôle : ("vars", {nom: valeur}) | ("fn", nom, [(appel, valeur)]) | ("out", texte)
EXERCICES = [
    ("calcul", 1, ("Un premier calcul", "A first calculation"),
     ("Calculez 12*7 - 5 et rangez le résultat dans la variable r.", "Compute 12*7 - 5 and store the result in the variable r."),
     ("Écrivez r = suivi de l'expression.", "Write r = followed by the expression."),
     "% Écrivez votre code ici\n", ("vars", {"r": 79})),
    ("vecteur", 1, ("Un vecteur régulier", "A regular vector"),
     ("Créez le vecteur v des nombres impairs de 1 à 9 (1 3 5 7 9) avec l'opérateur « : », puis calculez leur somme dans s.",
      "Create the vector v of odd numbers from 1 to 9 (1 3 5 7 9) with the « : » operator, then compute their sum in s."),
     ("v = début:pas:fin", "v = start:step:end"),
     "% v = ...\n% s = ...\n", ("vars", {"v": [1, 3, 5, 7, 9], "s": 25})),
    ("statistiques", 1, ("Moyenne et maximum", "Mean and maximum"),
     ("Le vecteur x contient des notes. Calculez leur moyenne dans m et la plus grande note dans M.",
      "The vector x holds grades. Compute their mean in m and the highest grade in M."),
     ("Regardez mean et max.", "Look at mean and max."),
     "x = [12 15 9 20 14];\n% m = ...\n% M = ...\n", ("vars", {"m": 14, "M": 20})),
    ("matrice", 2, ("Dans une matrice", "Inside a matrix"),
     ("A est le carré magique 4x4. Calculez la somme de sa diagonale dans t et extrayez sa deuxième colonne, sous forme de ligne, dans c.",
      "A is the 4x4 magic square. Compute the sum of its diagonal in t and extract its second column, as a row, in c."),
     ("trace(A) ; A(:, 2) donne une colonne, l'apostrophe la transpose.", "trace(A); A(:, 2) gives a column, the apostrophe transposes it."),
     "A = magic(4);\n% t = ...\n% c = ...\n", ("vars", {"t": 34, "c": [2, 11, 7, 14]})),
    ("boucle", 2, ("Somme des carrés", "Sum of squares"),
     ("Avec une boucle for, calculez dans s la somme des carrés des entiers de 1 à 10 (1 + 4 + 9 + …).",
      "With a for loop, compute in s the sum of the squares of the integers from 1 to 10 (1 + 4 + 9 + …)."),
     ("Mettez s = 0 avant la boucle, puis s = s + k^2.", "Put s = 0 before the loop, then s = s + k^2."),
     "s = 0;\n% for k = 1:10\n%   ...\n% end\n", ("vars", {"s": 385})),
    ("pairs", 2, ("Les nombres pairs", "Even numbers"),
     ("Dans p, mettez uniquement les nombres pairs du vecteur v = 1:20, sans boucle (indexation logique).",
      "In p, put only the even numbers of the vector v = 1:20, without a loop (logical indexing)."),
     ("mod(v, 2) == 0 donne un vecteur de vrai/faux qui sert d'indice.", "mod(v, 2) == 0 gives a true/false vector to use as an index."),
     "v = 1:20;\n% p = ...\n", ("vars", {"p": [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]})),
    ("texte", 1, ("Jouer avec un texte", "Playing with text"),
     ("Pour le texte s, rangez sa longueur dans n et sa version en majuscules dans u.",
      "For the text s, store its length in n and its uppercase version in u."),
     ("length et upper.", "length and upper."),
     "s = 'MiniLab';\n% n = ...\n% u = ...\n", ("vars", {"n": 7, "u": "MINILAB"})),
    ("tri", 1, ("Trier en décroissant", "Sort in descending order"),
     ("Rangez dans y les valeurs de x triées de la plus grande à la plus petite.", "Store in y the values of x sorted from largest to smallest."),
     ("sort accepte l'option 'descend'.", "sort accepts the 'descend' option."),
     "x = [5 2 9 1];\n% y = ...\n", ("vars", {"y": [9, 5, 2, 1]})),
    ("cellules", 3, ("Longueurs de mots", "Word lengths"),
     ("Rangez dans L le vecteur des longueurs des textes de la cellule c, avec cellfun.",
      "Store in L the vector of the lengths of the texts in the cell array c, using cellfun."),
     ("cellfun(@length, c)", "cellfun(@length, c)"),
     "c = {'a', 'bb', 'ccc'};\n% L = ...\n", ("vars", {"L": [1, 2, 3]})),
    ("signe", 2, ("Positif, négatif ou nul", "Positive, negative or zero"),
     ("Écrivez la fonction signe(x) qui renvoie le texte 'positif', 'negatif' ou 'nul' selon x.",
      "Write the function signe(x) that returns the text 'positif', 'negatif' or 'nul' depending on x."),
     ("if x > 0 … elseif x < 0 … else … end", "if x > 0 … elseif x < 0 … else … end"),
     "function r = signe(x)\n  % r = ...\nend\n",
     ("fn", "signe", [("signe(5)", "positif"), ("signe(-2)", "negatif"), ("signe(0)", "nul")])),
    ("factorielle", 3, ("La factorielle", "The factorial"),
     ("Écrivez la fonction factorielle(n) (n! = 1*2*…*n, avec 0! = 1) sans utiliser factorial.",
      "Write the function factorielle(n) (n! = 1*2*…*n, with 0! = 1) without using factorial."),
     ("Une boucle for k = 2:n qui multiplie un résultat initialisé à 1.", "A for k = 2:n loop that multiplies a result initialized to 1."),
     "function r = factorielle(n)\n  % r = ...\nend\n",
     ("fn", "factorielle", [("factorielle(5)", 120), ("factorielle(0)", 1), ("factorielle(1)", 1), ("factorielle(10)", 3628800)])),
    ("fibonacci", 3, ("Suite de Fibonacci", "Fibonacci sequence"),
     ("Écrivez fib(n) : fib(1) = fib(2) = 1 et fib(n) = fib(n-1) + fib(n-2).", "Write fib(n): fib(1) = fib(2) = 1 and fib(n) = fib(n-1) + fib(n-2)."),
     ("Avec une boucle, gardez les deux derniers termes ; ou écrivez-la de façon récursive.", "With a loop keep the last two terms; or write it recursively."),
     "function r = fib(n)\n  % r = ...\nend\n",
     ("fn", "fib", [("fib(1)", 1), ("fib(2)", 1), ("fib(10)", 55), ("fib(20)", 6765)])),
    ("affichage", 2, ("Afficher un message", "Display a message"),
     ("Le texte nom contient un prénom. Affichez exactement « Bonjour, Ana ! » avec fprintf (suivi d'un retour à la ligne).",
      "The text nom holds a first name. Print exactly “Bonjour, Ana !” with fprintf (followed by a newline)."),
     ("fprintf('Bonjour, %s !\\n', nom)", "fprintf('Bonjour, %s !\\n', nom)"),
     "nom = 'Ana';\n% fprintf(...)\n", ("out", "Bonjour, Ana !")),
]
BY_ID = {e[0]: e for e in EXERCICES}


def listing(done):
    return [{"id": e[0], "level": e[1], "title": list(e[2]), "statement": list(e[3]), "hint": list(e[4]),
             "start": e[5], "done": e[0] in done} for e in EXERCICES]


def header(e, lang):
    i = 1 if lang == "en" else 0
    lines = [f"% Exercice : {e[2][0]}" if i == 0 else f"% Exercise: {e[2][1]}"]
    lines += ["% " + l for l in e[3][i].split("\n")]
    return "\n".join(lines) + "\n\n"


def same(value, expected):
    if isinstance(expected, str):
        return isinstance(value, Char) and value.text() == expected
    if isinstance(value, (Char, Cell)) or value is None:
        return False
    try:
        a = np.asarray(numeric(value), dtype=float).flatten()
    except Exception:
        return False
    b = np.asarray(expected, dtype=float).flatten()
    return a.shape == b.shape and bool(np.allclose(a, b, rtol=1e-9, atol=1e-9))


def shown(value):
    try:
        return display(value, None).strip().replace("\n", " ")[:60]
    except Exception:
        return "?"


def run_limited(it, code, seconds=5):
    box = {}

    def work():
        try:
            it.run(code, "exercice.m")
        except BaseException as e:               # MError, KeyboardInterrupt…
            box["error"] = e
    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(seconds)
    if t.is_alive():
        it.stop = True
        t.join(2)
        return "Le programme tourne trop longtemps (boucle infinie ?)."
    e = box.get("error")
    return None if e is None else getattr(e, "message", None) or "Exécution interrompue."


def check(exercise_id, code):
    """Retourne {"ok": bool, "results": [{"ok", "text"}]} — la correction n'écrit rien sur le disque."""
    e = BY_ID.get(exercise_id)
    if e is None:
        raise ValueError("Exercice inconnu.")
    out = []
    it = Interpreter(write=out.append, read=lambda p: "")
    error = run_limited(it, code)
    if error:
        return {"ok": False, "results": [{"ok": False, "text": error}]}
    rule, results = e[6], []
    if rule[0] == "vars":
        for name, expected in rule[1].items():
            value = it.base.vars.get(name)
            if value is None:
                results.append({"ok": False, "text": f"La variable {name} n'existe pas encore."})
            elif same(value, expected):
                results.append({"ok": True, "text": f"{name} est correct."})
            else:
                results.append({"ok": False, "text": f"{name} vaut {shown(value)}, ce n'est pas ce qui est attendu."})
    elif rule[0] == "fn":
        for call, expected in rule[2]:
            sub = Interpreter(write=lambda t: None, read=lambda p: "")
            err = run_limited(sub, code + "\n__r = " + call + ";\n")
            value = sub.base.vars.get("__r")
            if err:
                results.append({"ok": False, "text": f"{call} : {err}"})
            elif same(value, expected):
                results.append({"ok": True, "text": f"{call} → {expected}"})
            else:
                results.append({"ok": False, "text": f"{call} donne {shown(value)} au lieu de {expected}."})
    else:
        text = "".join(out).strip()
        ok = text == rule[1]
        results.append({"ok": ok, "text": "Le message affiché est correct." if ok else f"Affiché : « {text} » ; attendu : « {rule[1]} »."})
    return {"ok": all(r["ok"] for r in results), "results": results}


def expected(exercise_id):
    """Ce que la correction attend, sans donner le programme : variables et valeurs, appels et résultats, ou texte affiché."""
    e = BY_ID.get(exercise_id)
    if e is None:
        raise ValueError("Exercice inconnu.")
    rule = e[6]
    if rule[0] == "vars":
        return {"kind": "vars", "items": [[k, str(v)] for k, v in rule[1].items()]}
    if rule[0] == "fn":
        return {"kind": "fn", "name": rule[1], "items": [[c, str(v)] for c, v in rule[2]]}
    return {"kind": "out", "items": [["", rule[1]]]}
