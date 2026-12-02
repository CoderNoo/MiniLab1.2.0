"""Explications des erreurs et vérification du code pendant la frappe."""
import os
import re

from .analyse import MError, parse

ADVICE = [
    (r"non reconnue", "Vérifiez l'orthographe et les majuscules. Une variable doit recevoir une valeur "
                      "avant d'être utilisée ; une fonction personnelle doit être dans le dossier courant."),
    (r"Indice invalide", "Le premier élément est x(1), pas x(0). Vérifiez la variable de boucle et les calculs d'indice."),
    (r"dépasse les limites", "Comparez l'indice avec la taille : numel(x) ou size(x). "
                             "Une boucle for k = 1:numel(x) évite ce problème."),
    (r"Produit matriciel", "Pour multiplier terme à terme, écrivez a .* b. Sinon, vérifiez size(a) et size(b)."),
    (r"Dimensions incompatibles", "Les deux tableaux doivent avoir la même taille. Affichez size(a) et size(b) ; "
                                  "une transposée a' est parfois nécessaire."),
    (r"Concaténation", "Pour [a b], même nombre de lignes ; pour [a; b], même nombre de colonnes."),
    (r"Bloc non terminé", "Chaque if, for, while, switch ou try se ferme par « end ». « elseif » s'écrit en un seul mot."),
    (r"n'a pas été refermé|sans ouverture", "Comptez les parenthèses et crochets ouverts et fermés."),
    (r"Chaîne de caractères", "Un texte commence et finit par le même guillemet. Pour une apostrophe : 'l''eau'."),
    (r"affecter|membre de gauche", "Exemple : if x == 3  (comparaison)  et  x = 3  (affectation)."),
    (r"virgule ou point-virgule", "Séparez les instructions par « ; », « , » ou un retour à la ligne. "
                                  "Un « * » est obligatoire : 2*x et non 2x."),
    (r"scalaires", "Utilisez & ou | pour des tableaux, ou all(...) / any(...) pour obtenir une seule valeur."),
    (r"singulière", "Le déterminant est nul : vérifiez det(A) ; les équations ne sont pas indépendantes."),
    (r"Récursion", "Vérifiez le cas d'arrêt de la fonction (par ex. if n <= 1)."),
    (r"Trop d'arguments|insuffisant", "Tapez « help nom_de_la_fonction » ou relisez la ligne function."),
    (r"n'a pas été définie", "La fonction doit donner une valeur à chaque sortie, dans tous les cas du if."),
    (r"même longueur", "plot(x, y) demande autant de valeurs dans x que dans y."),
    (r"trop grand|Mémoire", "Réduisez la taille demandée."),
]


def advice(message):
    return next((tip for pattern, tip in ADVICE if re.search(pattern, message)), "")


def check(it, code, path=None):
    """Retourne les problèmes visibles sans exécuter le code."""
    if len(code) > 200_000:
        return []
    try:
        body, functions = parse(code)
    except MError as e:
        return [{"severity": "error", "line": e.line or 1, "col": e.col, "message": e.message,
                 "advice": advice(e.message), "fix": e.fix}]
    except RecursionError:
        return [{"severity": "error", "line": 1, "message": "Expression trop imbriquée."}]
    try:
        return unknown_names(it, body, functions, path)
    except RecursionError:
        return []


def unknown_names(it, body, functions, path):
    """Avertissements : noms qui ne sont ni des variables ni des fonctions connues."""
    defined, used, dynamic = set(functions) | {"varargin", "varargout"}, [], False

    def walk(node, line, local):
        if isinstance(node, list):
            for child in node:
                walk(child, line, local)
            return
        if not isinstance(node, tuple) or not node:
            return
        kind = node[0]
        if kind == "id":
            if node[1] not in local:
                used.append((node[1], line))
        elif kind == "anon":
            walk(node[2], line, local | set(node[1]))
        elif kind in ("chain", "()", "{}"):
            for child in node[1:]:
                walk(child, line, local)
        elif kind not in ("num", "str", "funchandle", "."):
            for child in node:
                walk(child, line, local)

    def target(t, line):
        if t:
            defined.add(t[0])
            for _, args in t[1]:
                if isinstance(args, list):
                    walk(args, line, set())

    def statements(block):
        nonlocal dynamic
        for st in block:
            kind, line = st[0], st[1]
            if kind == "assign":
                target(st[2], line)
                walk(st[3], line, set())
            elif kind == "multi":
                for t in st[2]:
                    target(t, line)
                walk(st[3], line, set())
            elif kind == "expr":
                walk(st[2], line, set())
            elif kind == "command":
                dynamic = dynamic or st[2] in ("load", "run", "cd")
                used.append((st[2], line))
            elif kind == "for":
                defined.add(st[2])
                walk(st[3], line, set())
                statements(st[4])
            elif kind == "while":
                walk(st[2], line, set())
                statements(st[3])
            elif kind == "if":
                for cond, inner in st[2]:
                    walk(cond, line, set())
                    statements(inner)
                statements(st[3])
            elif kind == "switch":
                walk(st[2], line, set())
                for case, inner in st[3]:
                    walk(case, line, set())
                    statements(inner)
                statements(st[4])
            elif kind == "try":
                statements(st[2])
                defined.add(st[3])
                statements(st[4])
            elif kind in ("global", "persistent"):
                defined.update(st[2])

    statements(body)
    for f in functions.values():
        defined.update(f["params"], f["outs"])
        statements(f["body"])
    # le code peut créer des variables d'une façon invisible ici : on ne dit rien
    if dynamic or any(name in ("load", "run", "cd", "eval") for name, _ in used):
        return []

    known = set(it.builtins) | defined | set(it.base.vars)
    for folder in {it.cwd, os.path.dirname(path) if path else it.cwd}:
        try:
            names = os.listdir(folder)
        except OSError:
            continue
        known |= {n[:-2] for n in names if n.endswith(".m")}
    problems, seen = [], set()
    from .interpreteur import suggestions
    for name, line in sorted(used, key=lambda u: u[1]):
        if name in known or (name, line) in seen or len(problems) >= 30:
            continue
        seen.add((name, line))
        close = suggestions(name, known)
        problems.append({"severity": "warning", "line": line,
                         "message": f"« {name} » n'est ni une variable ni une fonction connue."
                                    + (f" Vouliez-vous dire : {', '.join(close)} ?" if close else ""),
                         "fix": (name, close) if close else None})
    return problems
