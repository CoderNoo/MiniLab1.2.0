"""Pont entre MiniLab et SymPy. Reçoit des arbres de données (jamais du texte à évaluer ni du code) et en renvoie."""
import re
import operator
import sympy as sp

FONCTIONS = {"sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
             "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh, "exp": sp.exp, "log": sp.log, "abs": sp.Abs, "erf": sp.erf, "erfc": sp.erfc,
             "heaviside": sp.Heaviside, "dirac": sp.DiracDelta}
NOMS_SORTIE = {sp.sin: "sin", sp.cos: "cos", sp.tan: "tan", sp.asin: "asin", sp.acos: "acos", sp.atan: "atan", sp.sinh: "sinh",
               sp.cosh: "cosh", sp.tanh: "tanh", sp.exp: "exp", sp.log: "log", sp.Abs: "abs", sp.erf: "erf", sp.erfc: "erfc", sp.Heaviside: "heaviside", sp.DiracDelta: "dirac"}
CONSTANTES = {"pi": sp.pi, "E": sp.E, "I": sp.I, "oo": sp.oo}
NOM = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,30}")


def vers_sympy(t):
    k = t[0]
    if k == "s":
        return sp.Symbol(t[1])
    if k == "i":
        return sp.Integer(int(t[1]))
    if k == "q":
        return sp.Rational(int(t[1]), int(t[2]))
    if k == "f":
        return sp.Float(t[1])
    if k == "c":
        return CONSTANTES[t[1]]
    if k == "+":
        return sp.Add(*[vers_sympy(x) for x in t[1]])
    if k == "*":
        return sp.Mul(*[vers_sympy(x) for x in t[1]])
    if k == "^":
        return vers_sympy(t[1]) ** vers_sympy(t[2])
    if k == "fn":
        return FONCTIONS[t[1]](*[vers_sympy(x) for x in t[2]])
    if k == "=":
        return sp.Eq(vers_sympy(t[1]), vers_sympy(t[2]), evaluate=False)
    if k == "l":
        return [vers_sympy(x) for x in t[1]]
    raise ValueError("Expression non reconnue.")


def vers_arbre(e):
    if isinstance(e, (list, tuple, set, frozenset)) or isinstance(e, sp.FiniteSet):
        return ["l", [vers_arbre(x) for x in e]]
    if e.is_Symbol:
        if not NOM.fullmatch(e.name):
            raise ValueError("Nom de variable non pris en charge.")
        return ["s", e.name]
    if e.is_Integer:
        return ["i", str(int(e))]
    if e.is_Rational:
        return ["q", str(e.p), str(e.q)]
    if e.is_Float:
        return ["f", repr(float(e))]
    for nom, c in CONSTANTES.items():
        if e == c:
            return ["c", nom]
    if e.is_Add:
        return ["+", [vers_arbre(x) for x in e.args]]
    if e.is_Mul:
        return ["*", [vers_arbre(x) for x in e.args]]
    if e.is_Pow:
        return ["^", vers_arbre(e.args[0]), vers_arbre(e.args[1])]
    if isinstance(e, sp.Equality):
        return ["=", vers_arbre(e.lhs), vers_arbre(e.rhs)]
    nom = NOMS_SORTIE.get(e.func)
    if nom:
        return ["fn", nom, [vers_arbre(x) for x in e.args]]
    if isinstance(e, sp.Integral):
        raise ValueError("Cette intégrale n'a pas d'expression exacte simple.")
    raise ValueError("Résultat non pris en charge : " + re.sub(r"[^A-Za-z0-9_]", "", str(type(e)).split(".")[-1])[:40])


def texte(e):
    if isinstance(e, (list, tuple, set, frozenset)) or isinstance(e, sp.FiniteSet):
        return "[" + "; ".join(texte(x) for x in e) + "]" if len(list(e)) else "[]"
    if isinstance(e, sp.Equality):
        return texte(e.lhs) + " == " + texte(e.rhs)
    s = sp.sstr(e).replace("**", "^")
    s = re.sub(r"\bI\b", "1i", s)
    s = s.replace("zoo", "Inf").replace("-oo", "-Inf").replace("oo", "Inf")
    s = re.sub(r"\bAbs\(", "abs(", s)
    return s


def sortie(e):
    return {"t": vers_arbre(e), "s": texte(e)}


def un_symbole(a, i, nom):
    if len(a) <= i:
        symboles = sorted(a[0].free_symbols, key=lambda s: s.name)
        if len(symboles) != 1:
            raise ValueError(f"{nom} : précisez la variable (par exemple {nom}(f, x)).")
        return symboles[0]
    if not a[i].is_Symbol:
        raise ValueError(f"{nom} : l'argument {i + 1} doit être une variable créée par syms.")
    return a[i]


def appeler(fn, args):
    a = [vers_sympy(x) for x in args]
    if fn.startswith("op"):
        o = fn[2:]
        if o == "neg":
            return sortie(-a[0])
        if len(a) != 2:
            raise ValueError("Opération invalide.")
        if o == "==":
            return sortie(sp.Eq(a[0], a[1], evaluate=False))
        return sortie({"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv, "^": operator.pow}[o](a[0], a[1]))
    if fn in FONCTIONS and len(a) == 1:
        return sortie(FONCTIONS[fn](a[0]))
    if fn == "sqrt" and len(a) == 1:
        return sortie(sp.sqrt(a[0]))
    if fn == "sym" and len(a) == 1:
        return sortie(sp.nsimplify(a[0], rational=True))
    if fn == "diff":
        x = un_symbole(a, 1, "diff")
        n = int(a[2]) if len(a) > 2 else 1
        if not 1 <= n <= 20:
            raise ValueError("diff : l'ordre de dérivation doit être entre 1 et 20.")
        return sortie(sp.diff(a[0], x, n))
    if fn == "int":
        x = un_symbole(a, 1, "int")
        if len(a) == 4:
            return sortie(sp.integrate(a[0], (x, a[2], a[3])))
        return sortie(sp.integrate(a[0], x))
    if fn == "solve":
        eq = a[0]
        x = un_symbole(a, 1, "solve") if len(a) > 1 else None
        if x is None:
            symboles = sorted(sp.sympify(eq.lhs - eq.rhs if isinstance(eq, sp.Equality) else eq).free_symbols, key=lambda s: s.name)
            if len(symboles) != 1:
                raise ValueError("solve : précisez la variable (par exemple solve(équation, x)).")
            x = symboles[0]
        res = sp.solve(eq, x)
        return sortie(res if len(res) != 1 else res[0])
    if fn == "simplify":
        return sortie(sp.simplify(a[0]))
    if fn == "expand":
        return sortie(sp.expand(a[0]))
    if fn == "factor":
        return sortie(sp.factor(a[0]))
    if fn == "subs" and len(a) == 3:
        return sortie(a[0].subs(a[1], a[2]))
    if fn == "limit" and len(a) in (3, 4):
        return sortie(sp.limit(a[0], a[1], a[2]))
    if fn == "double" and len(a) == 1:
        v = complex(sp.N(a[0]))
        if v.imag != 0:
            raise ValueError("double : le résultat est complexe, MiniLab ne le convertit pas encore.")
        return {"nombre": v.real}
    if fn == "taylor" and 1 <= len(a) <= 4:
        x = un_symbole(a, 1, "taylor")
        point = a[2] if len(a) > 2 else sp.Integer(0)
        ordre = int(a[3]) if len(a) > 3 else 6                 # comme Matlab : 6 termes, jusqu'au degré 5
        if not 1 <= ordre <= 30:
            raise ValueError("taylor : l'ordre doit être entre 1 et 30.")
        return sortie(sp.series(a[0], x, point, ordre).removeO())
    if fn == "laplace" and 1 <= len(a) <= 3:
        t = a[1] if len(a) > 1 else (sp.Symbol("t") if sp.Symbol("t") in a[0].free_symbols else un_symbole(a, 1, "laplace"))
        s = a[2] if len(a) > 2 else sp.Symbol("s")
        positif = sp.Symbol("tau", positive=True)
        res = sp.laplace_transform(a[0].subs(t, positif), positif, s, noconds=True)
        if res.has(sp.LaplaceTransform):
            raise ValueError("laplace : pas de transformée connue pour cette expression.")
        return sortie(res)
    if fn == "ilaplace" and 1 <= len(a) <= 3:
        s = a[1] if len(a) > 1 else (sp.Symbol("s") if sp.Symbol("s") in a[0].free_symbols else un_symbole(a, 1, "ilaplace"))
        t = a[2] if len(a) > 2 else sp.Symbol("t")
        positif = sp.Symbol(t.name, positive=True)              # t > 0 : la solution causale, sans échelon à écrire
        res = sp.inverse_laplace_transform(a[0], s, positif)
        if res.has(sp.InverseLaplaceTransform):
            raise ValueError("ilaplace : pas de transformée inverse connue pour cette expression.")
        return sortie(res.subs(positif, t))
    if fn == "symsum" and len(a) in (3, 4):
        k = a[1] if len(a) == 4 else un_symbole(a[:1], 1, "symsum")
        res = sp.summation(a[0], (k, a[-2], a[-1]))
        if res.has(sp.Sum):
            raise ValueError("symsum : cette somme n'a pas d'expression exacte simple.")
        return sortie(res)
    if fn == "partfrac" and len(a) in (1, 2):
        return sortie(sp.apart(a[0], un_symbole(a, 1, "partfrac")))
    if fn == "collect" and len(a) == 2:
        return sortie(sp.collect(sp.expand(a[0]), a[1]))
    if fn == "vpasolve" and 1 <= len(a) <= 3:
        eq = a[0].lhs - a[0].rhs if isinstance(a[0], sp.Equality) else a[0]
        x = un_symbole([eq] + a[1:2], 1, "vpasolve")
        if len(a) > 2:
            res = [sp.nsolve(eq, x, a[2])]
        elif eq.is_polynomial(x):
            res = sp.Poly(eq, x).nroots()
        else:
            res = [sp.nsolve(eq, x, 1)]
        res = [sp.Float(r, 15) if r.is_real else r.evalf(15) for r in res]
        return sortie(res if len(res) != 1 else res[0])
    raise ValueError(f"{fn} : appel non pris en charge.")
