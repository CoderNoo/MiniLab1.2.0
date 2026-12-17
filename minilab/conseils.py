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
    (r"tableau de cellules", "Une cellule se lit avec des accolades : c{1} donne son contenu, alors que c(1) donne encore une cellule."),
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

import re as _re

_MATLAB_REGLES = [
    (_re.compile(r"\b(endif|endwhile|endfor|endfunction|endswitch|end_try_catch|end_unwind_protect)\b"),
     "Matlab ne connaît pas cette fin de bloc : écrivez simplement « end »."),
    (_re.compile(r"!="), "Matlab refuse « != » : écrivez « ~= »."),
    (_re.compile(r"(?<![\w.])printf\s*\("), "Matlab n'a pas « printf » : écrivez « fprintf »."),
    (_re.compile(r"\b\w+\s*(\+\+|--)\s*(;|$)"), "Matlab n'a pas « ++ » ni « -- » : écrivez « i = i + 1 »."),
    (_re.compile(r"[A-Za-z_]\w*\s*(\+=|-=|\*=|/=)"), "Matlab n'a pas « += », « -= », « *= » ni « /= » : écrivez « x = x + … »."),
    (_re.compile(r"\)\("), "Matlab refuse deux parenthèses collées sur un tableau, comme « magic(4)(2) » : passez par une variable."),
    (_re.compile(r"\b(unwind_protect|do\s*$|until\b)"), "Cette structure existe sous Octave mais pas sous Matlab."),
]


def _sans_textes(ligne):
    """Remplace les textes entre quotes par des espaces et coupe au commentaire « % » ; la quote de transposition n'est pas un texte."""
    sortie, i, n, prec = [], 0, len(ligne), ""
    while i < n:
        c = ligne[i]
        if c == "%":
            break
        if c == '"' or (c == "'" and not (prec.isalnum() or prec in "_)]}'.")):
            fin = c
            j = i + 1
            while j < n:
                if ligne[j] == fin:
                    if j + 1 < n and ligne[j + 1] == fin:
                        j += 2
                        continue
                    break
                j += 1
            sortie.append(" " * (min(j, n - 1) - i + 1))
            i, prec = j + 1, "'"
            continue
        sortie.append(c)
        if not c.isspace():
            prec = c
        i += 1
    return "".join(sortie)


def matlab_incompatible(code):
    """Avertissements : ce que MiniLab accepte mais que Matlab refuserait, pour qu'un fichier MiniLab s'ouvre aussi dans Matlab."""
    avis = []
    for numero, ligne in enumerate(code.splitlines(), 1):
        brut = _sans_textes(ligne)
        if "#" in brut:
            avis.append({"severity": "warning", "line": numero, "message": "Matlab n'accepte pas « # » pour un commentaire : écrivez « % »."})
            brut = brut.split("#", 1)[0]
        for motif, message in _MATLAB_REGLES:
            if motif.search(brut):
                avis.append({"severity": "warning", "line": numero, "message": message})
    return avis[:20]


def check(it, code, path=None, libs=None):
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
        return sorted(unknown_names(it, body, functions, path, libs, libs) + matlab_incompatible(code), key=lambda p: p["line"])[:40]
    except RecursionError:
        return []


def unknown_names(it, body, functions, path, libs=None, libs_all=None):
    """Avertissements : noms qui ne sont ni des variables ni des fonctions connues."""
    defined, used, dynamic = set(functions) | {"varargin", "varargout"}, [], False
    calls, shadows, extra = [], {}, []      # appels de fonctions de l'utilisateur ; noms de fonctions écrasés ; avis divers
    mine = dict(libs_all or {})
    mine.update(functions)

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
            if kind == "chain" and isinstance(node[1], tuple) and node[1][:1] == ("id",) and node[2] \
                    and isinstance(node[2][0], tuple) and node[2][0][0] == "()" and node[1][1] not in local:
                calls.append((node[1][1], len(node[2][0][1]), None, line))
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
                if not st[2][1] and st[2][0] in it.builtins and st[2][0] not in ("i", "j", "e", "pi", "eps", "ans", "Inf", "NaN", "inf", "nan"):
                    shadows.setdefault(st[2][0], line)
                target(st[2], line)
                walk(st[3], line, set())
            elif kind == "multi":
                for t in st[2]:
                    target(t, line)
                walk(st[3], line, set())
                rhs = st[3]
                if isinstance(rhs, tuple) and rhs[0] == "chain" and rhs[1][:1] == ("id",):
                    calls.append((rhs[1][1], None, len(st[2]), line))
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
        outer, defined = defined, set()
        statements(f["body"])
        inner, defined = defined, outer
        defined.update(f["params"], f["outs"], inner)
        for out in f["outs"]:
            if out not in inner and out not in f["params"] and out != "varargout":
                extra.append({"severity": "warning", "line": f["line"],
                              "message": f"La fonction « {f['name']} » ne donne jamais de valeur à sa sortie « {out} » : ajoutez une ligne « {out} = … »."})
    # le code peut créer des variables d'une façon invisible ici : on ne dit rien
    if dynamic or any(name in ("load", "run", "cd", "eval") for name, _ in used):
        return []

    for name, nargs, nouts, line in calls:
        f = mine.get(name)
        if not f or (name in defined - set(mine)):            # c'est une variable, pas la fonction
            continue
        if nargs is not None and nargs > len(f["params"]) and "varargin" not in f["params"]:
            extra.append({"severity": "warning", "line": line,
                          "message": f"« {name} » accepte {len(f['params'])} argument(s) au plus, mais {nargs} sont fournis."})
        if nouts is not None and nouts > max(len(f["outs"]), 1) and "varargout" not in f["outs"]:
            extra.append({"severity": "warning", "line": line,
                          "message": f"« {name} » ne retourne que {len(f['outs'])} valeur(s), mais {nouts} sont demandées."})
    for name, line in shadows.items():
        extra.append({"severity": "warning", "line": line,
                      "message": f"« {name} » est aussi une fonction de MiniLab : après cette ligne, {name}(…) ne sera plus la fonction. "
                                 f"Choisissez un autre nom de variable, ou tapez « clear {name} » pour la retrouver."})

    known = set(it.builtins) | defined | set(it.base.vars) | set(it.loaded_functions) | set(libs or ())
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
    return sorted(problems + extra, key=lambda p: p["line"])[:40]
