"""Opérateurs et fonctions intégrées."""
import io
import math
import os
import re
import time
import base64
import numpy as np

from .analyse import MError, KEYWORDS
from .protection import check_write
from .valeurs import (temporel, Sym, Lti, Char, Cell, Struct, Func, num, numeric, size_of, class_of, scalar,
                      integer, text_of, truth, display, summary, fmt_scalar, StructArray, is_int, cast_int, Integer, FORMATS)

BUILTINS = {}
HELP = {}


def builtin(name, usage="", doc=""):
    def register(f):
        BUILTINS[name] = f
        HELP[name] = (usage or name, doc)
        return f
    return register


def limit(*dims):
    total = 1
    for d in dims:
        total *= max(d, 0)
    if total > 20_000_000:
        raise MError(f"Tableau demandé trop grand ({total} éléments).")


# ------------------------------------------------------------------ opérateurs
def compatible(a, b, op):
    for x, y in zip(a.shape, b.shape):
        if x != y and x != 1 and y != 1:
            raise MError(f"Dimensions incompatibles pour « {op} » : "
                         f"{a.shape[0]}x{a.shape[1]} et {b.shape[0]}x{b.shape[1]}.")
    limit(*[max(x, y) for x, y in zip(a.shape, b.shape)])


def power(a, b):
    if not np.iscomplexobj(a) and not np.iscomplexobj(b) and np.any((a < 0) & (b != np.round(b))):
        a = a.astype(complex)
    return np.power(a, b)


ELEMENTWISE = {
    "+": np.add, "-": np.subtract, ".*": np.multiply, "./": np.divide,
    ".\\": lambda a, b: np.divide(b, a), ".^": power,
    "==": np.equal, "~=": np.not_equal,
    "<": lambda a, b: np.less(a.real, b.real), "<=": lambda a, b: np.less_equal(a.real, b.real),
    ">": lambda a, b: np.greater(a.real, b.real), ">=": lambda a, b: np.greater_equal(a.real, b.real),
    "&": np.logical_and, "|": np.logical_or,
}


def solve(a, b):
    if a.shape[0] != b.shape[0]:
        raise MError("Dimensions incompatibles pour la division matricielle.")
    if a.shape[0] == a.shape[1]:
        try:
            if np.linalg.cond(a) > 1e15:
                raise np.linalg.LinAlgError
            return np.linalg.solve(a, b)
        except np.linalg.LinAlgError:
            raise MError("Matrice singulière : le système n'a pas de solution unique.")
    return np.linalg.lstsq(a, b, rcond=None)[0]


_SCALAR_OPS = {
    "+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b, ".*": lambda a, b: a * b,
    "/": lambda a, b: a / b, "./": lambda a, b: a / b,
    "<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b,
    "==": lambda a, b: a == b, "~=": lambda a, b: a != b,
    "^": lambda a, b: a ** b if (a >= 0 or b == int(b)) else None,
    ".^": lambda a, b: a ** b if (a >= 0 or b == int(b)) else None,
}


def binary(op, x, y):
    if temporel(x) or temporel(y):
        from . import temps
        return temps.operate(op, x, y)
    if isinstance(x, Lti) or isinstance(y, Lti):
        from . import fonctions_signal
        return fonctions_signal.operation(op, x, y)
    if isinstance(x, Sym) or isinstance(y, Sym):
        from . import extensions
        return extensions.operation(op, x, y)
    # chemin rapide : deux nombres réels ordinaires (le cas le plus fréquent dans une boucle)
    if (type(x) is np.ndarray and type(y) is np.ndarray and x.shape == (1, 1) and y.shape == (1, 1)
            and x.dtype == np.float64 and y.dtype == np.float64 and op in _SCALAR_OPS):
        try:
            r = _SCALAR_OPS[op](float(x[0, 0]), float(y[0, 0]))
        except (ZeroDivisionError, OverflowError, ValueError):
            r = None
        if r is not None:
            return np.array([[r]])
    if is_int(x) or is_int(y):
        return integer_binary(op, x, y)
    return float_binary(op, x, y)


def integer_binary(op, x, y):
    if is_int(x) and is_int(y) and x.dtype != y.dtype:
        raise MError(f"Opération impossible entre {x.dtype.name} et {y.dtype.name}.")
    dtype = x.dtype if is_int(x) else y.dtype
    result = float_binary(op, numeric(x).astype(float), numeric(y).astype(float))
    return result if result.dtype == bool else cast_int(result, dtype)


def float_binary(op, x, y):
    a, b = numeric(x), numeric(y)
    with np.errstate(all="ignore"):
        if op == "*" and a.size != 1 and b.size != 1:
            if a.shape[1] != b.shape[0]:
                raise MError(f"Produit matriciel impossible : {a.shape[0]}x{a.shape[1]} * "
                             f"{b.shape[0]}x{b.shape[1]}. Pour multiplier élément par élément, utilisez « .* ».")
            limit(a.shape[0], b.shape[1])
            return a @ b
        if op == "/" and b.size != 1:
            return solve(b.T, a.T).T
        if op == "\\" and a.size != 1:
            return solve(a, b)
        if op == "^" and (a.size != 1 or b.size != 1):
            if b.size == 1 and a.shape[0] == a.shape[1] and b.flat[0] == int(b.flat[0].real):
                return np.linalg.matrix_power(a, int(b.flat[0].real))
            raise MError("« ^ » demande une matrice carrée et un exposant entier ; "
                         "élément par élément, utilisez « .^ ».")
        op2 = {"*": ".*", "/": "./", "\\": ".\\", "^": ".^"}.get(op, op)
        compatible(a, b, op)
        return ELEMENTWISE[op2](a, b)


def unary(op, v):
    if temporel(v):
        from . import temps
        return temps.unary(op, v)
    if isinstance(v, Lti):
        from . import fonctions_signal
        return fonctions_signal.operation("*", num(np.array(-1.0)), v) if op == "-" else v
    if isinstance(v, Sym):
        from . import extensions
        return v if op == "+" else extensions.operation("neg" if op == "-" else op, v)
    if isinstance(v, Cell) and op == "'":
        return Cell(v.a.T)
    a = numeric(v)
    if op == "-":
        return cast_int(-a.astype(float), a.dtype) if is_int(a) else -a
    if op == "+":
        return a
    if op == "~":
        return a == 0
    return a.T.conj() if op == "'" and isinstance(v, np.ndarray) else \
        (Char(a.T) if isinstance(v, Char) else Cell(v.a.T) if isinstance(v, Cell) else a.T)


def join(items, axis):
    if not items:
        return np.zeros((0, 0))
    if any(temporel(v) for v in items):
        from . import temps
        return temps.concat(items, axis)
    if any(isinstance(v, (Struct, Func)) for v in items):
        if len(items) == 1:
            return items[0]
        raise MError("Impossible de concaténer ces valeurs (utilisez des cellules { }).")
    is_cell = any(isinstance(v, Cell) for v in items)
    if is_cell:
        arrays = []
        for v in items:
            if isinstance(v, Cell):
                arrays.append(v.a)
            else:
                box = np.empty((1, 1), dtype=object)
                box[0, 0] = v
                arrays.append(box)
    else:
        is_char = any(isinstance(v, Char) for v in items)
        arrays = [numeric(v) if not isinstance(v, np.ndarray) else v for v in items]
        if is_char:
            arrays = [a.astype(float) for a in arrays]
        whole = next((a.dtype for a in arrays if is_int(a)), None)
        if whole is not None:
            arrays = [cast_int(a, whole) for a in arrays]
    kept = [a for a in arrays if a.size] or arrays[:1]
    other = 1 - axis
    if len({a.shape[other] for a in kept}) > 1:
        word = "lignes" if axis == 1 else "colonnes"
        raise MError(f"Concaténation impossible : les éléments n'ont pas le même nombre de {word}.")
    limit(sum(a.size for a in kept))
    out = np.concatenate(kept, axis=axis)
    if is_cell:
        return Cell(out)
    if is_char:
        return Char(out)
    return out.view(Integer) if whole is not None else out


def concat(rows):
    return join([join(r, 1) for r in rows], 0)


# ------------------------------------------------------------------ maths
def elementwise(name, func, doc, complex_if=None):
    def f(it, args, nargout):
        a = numeric(args[0])
        if len(args) != 1:
            raise MError(f"« {name} » attend un seul argument.")
        if complex_if is not None and not np.iscomplexobj(a) and np.any(complex_if(a)):
            a = a.astype(complex)
        with np.errstate(all="ignore"):
            out = num(func(a))
        return cast_int(out, a.dtype) if is_int(a) and out.dtype != bool and name != "double" else out
    builtin(name, f"{name}(x)", doc)(f)


for _n, _f, _d in [
    ("sin", np.sin, "Sinus (radians)"), ("cos", np.cos, "Cosinus"), ("tan", np.tan, "Tangente"),
    ("atan", np.arctan, "Arc tangente"), ("sinh", np.sinh, "Sinus hyperbolique"),
    ("cosh", np.cosh, "Cosinus hyperbolique"), ("tanh", np.tanh, "Tangente hyperbolique"),
    ("exp", np.exp, "Exponentielle"), ("abs", np.abs, "Valeur absolue"),
    ("floor", np.floor, "Arrondi inférieur"), ("ceil", np.ceil, "Arrondi supérieur"),
    ("fix", np.trunc, "Arrondi vers zéro"), ("sign", np.sign, "Signe"),
    ("real", np.real, "Partie réelle"), ("imag", np.imag, "Partie imaginaire"),
    ("conj", np.conj, "Conjugué"), ("angle", np.angle, "Argument complexe"),
    ("isnan", np.isnan, "Vrai si NaN"), ("isinf", np.isinf, "Vrai si infini"),
    ("isfinite", np.isfinite, "Vrai si fini"), ("logical", lambda a: a != 0, "Conversion en booléen"),
    ("double", lambda a: a.astype(complex if np.iscomplexobj(a) else float), "Conversion en réel")]:
    elementwise(_n, _f, _d)
elementwise("sqrt", np.sqrt, "Racine carrée", lambda a: a < 0)
elementwise("log", np.log, "Logarithme népérien", lambda a: a < 0)
elementwise("log2", np.log2, "Logarithme base 2", lambda a: a < 0)
elementwise("log10", np.log10, "Logarithme base 10", lambda a: a < 0)
elementwise("asin", np.arcsin, "Arc sinus", lambda a: np.abs(a) > 1)
elementwise("acos", np.arccos, "Arc cosinus", lambda a: np.abs(a) > 1)


@builtin("round", "round(x, n)", "Arrondi")
def _round(it, a, n):
    x = numeric(a[0])
    f = 10.0 ** (integer(a[1]) if len(a) > 1 else 0)
    return num(np.sign(x) * np.floor(np.abs(x) * f + 0.5) / f)


_SCALAR_TWO = {"mod": lambda p, q: p if q == 0 else p % q,
               "rem": lambda p, q: p if q == 0 else math.fmod(p, q)}


def two(name, func, doc):
    @builtin(name, f"{name}(a, b)", doc)
    def f(it, args, nargout):
        x, y = args[0], args[1]
        if name in _SCALAR_TWO and type(x) is np.ndarray and type(y) is np.ndarray and x.shape == y.shape == (1, 1) \
                and x.dtype == y.dtype == np.float64:                      # deux nombres ordinaires : sans passer par numpy
            p, q = float(x[0, 0]), float(y[0, 0])
            if p == p and q == q and abs(p) != float("inf") and abs(q) != float("inf"):
                return np.array([[_SCALAR_TWO[name](p, q)]])
        a, b = numeric(args[0]), numeric(args[1])
        compatible(a, b, name)
        with np.errstate(all="ignore"):
            return num(func(a, b))


two("mod", lambda a, b: np.where(b == 0, a, np.mod(a, b)), "Modulo")
two("rem", lambda a, b: np.where(b == 0, a, np.fmod(a, b)), "Reste de la division")
two("atan2", np.arctan2, "Arc tangente à 4 quadrants")
two("power", power, "Puissance élément par élément")
two("hypot", np.hypot, "Hypoténuse")
two("xor", np.logical_xor, "OU exclusif")


def ints(v):
    a = numeric(v)
    if np.any(a != np.round(a)):
        raise MError("Les arguments doivent être des entiers.")
    return a.astype(np.int64)


two_int = lambda name, func, doc: builtin(name, f"{name}(a, b)", doc)(
    lambda it, a, n: num(func(ints(a[0]), ints(a[1]))))
two_int("gcd", np.gcd, "Plus grand commun diviseur")
two_int("lcm", np.lcm, "Plus petit commun multiple")


@builtin("factorial", "factorial(n)", "Factorielle")
def _factorial(it, a, n):
    x = ints(a[0])
    if np.any(x < 0):
        raise MError("factorial attend des entiers positifs.")
    return num(np.vectorize(lambda k: float(math.factorial(k)) if k <= 170 else np.inf, otypes=[float])(x))


@builtin("primes", "primes(n)", "Nombres premiers jusqu'à n")
def _primes(it, a, n):
    m = int(scalar(a[0]))
    limit(m)
    if m < 2:
        return np.zeros((1, 0))
    s = np.ones(m + 1, bool)
    s[:2] = False
    for i in range(2, int(m ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = False
    return num(np.flatnonzero(s))


@builtin("isprime", "isprime(x)", "Vrai si premier")
def _isprime(it, a, n):
    def p(k):
        return k > 1 and all(k % d for d in range(2, math.isqrt(k) + 1))
    return num(np.vectorize(p, otypes=[bool])(ints(a[0])))


# ------------------------------------------------------------------ réductions
def dim_of(a, args, pos):
    if len(args) > pos:
        d = integer(args[pos], "La dimension")
        if d not in (1, 2):
            raise MError("La dimension doit être 1 ou 2.")
        return d - 1
    return 1 if a.shape[0] == 1 else 0


def nan_flag(args):
    """Retire 'omitnan' / 'includenan' des arguments ; renvoie (args, omit)."""
    omit = False
    keep = []
    for v in args:
        if isinstance(v, Char) and v.text().lower() in ("omitnan", "includenan", "omitmissing", "includemissing"):
            omit = v.text().lower() in ("omitnan", "omitmissing")
        else:
            keep.append(v)
    return keep, omit


NAN_VERSION = {"sum": np.nansum, "prod": np.nanprod, "mean": np.nanmean, "median": np.nanmedian,
               "std": np.nanstd, "var": np.nanvar}


def reduction(name, func, doc, empty=np.nan):
    @builtin(name, f"{name}(x, dim)", doc)
    def f(it, args, nargout):
        args, omit = nan_flag(args)
        a = numeric(args[0])
        whole = a.dtype if is_int(a) else None
        if whole is not None:
            a = np.asarray(a, dtype=float)
        if a.shape == (0, 0):
            return num(empty)
        d = dim_of(a, args, 1)
        if a.shape[d] == 0:
            return num(np.full((1, a.shape[1]) if d == 0 else (a.shape[0], 1), empty))
        with np.errstate(all="ignore"):
            out = num((NAN_VERSION[name] if omit and name in NAN_VERSION else func)(a, axis=d, keepdims=True))
        # comme MATLAB : la somme d'entiers est un double, la médiane et le mode gardent le type
        return cast_int(out, whole) if whole is not None and name in ("median", "mode") else out


reduction("sum", np.sum, "Somme", 0.0)
reduction("prod", np.prod, "Produit", 1.0)
reduction("mean", np.mean, "Moyenne")
reduction("median", np.median, "Médiane")
reduction("any", lambda a, **k: np.any(a != 0, **k), "Vrai si au moins un non nul", False)
reduction("all", lambda a, **k: np.all(a != 0, **k), "Vrai si tous non nuls", True)


def spread(name, func, doc):
    @builtin(name, f"{name}(x, w, dim)", doc)
    def f(it, args, nargout):
        args, omit = nan_flag(args)
        a = numeric(args[0])
        w = int(scalar(args[1])) if len(args) > 1 and size_of(args[1]) == (1, 1) else 0
        d = dim_of(a, args, 2)
        ddof = 0 if w == 1 or a.shape[d] == 1 else 1
        return num((NAN_VERSION[name] if omit else func)(a, axis=d, ddof=ddof, keepdims=True))


spread("std", np.std, "Écart type")
spread("var", np.var, "Variance")


def cumulative(name, func, doc):
    @builtin(name, f"{name}(x, dim)", doc)
    def f(it, args, nargout):
        a = numeric(args[0])
        return num(func(a, axis=dim_of(a, args, 1)))


cumulative("cumsum", np.cumsum, "Somme cumulée")
cumulative("cumprod", np.cumprod, "Produit cumulé")


def extremum(name, pick, argpick, doc):
    @builtin(name, f"{name}(x) ou {name}(a, b)", doc)
    def f(it, args, nargout):
        args, _ = nan_flag(args)
        a = numeric(args[0])
        if len(args) >= 2 and size_of(args[1]) != (0, 0):
            b = numeric(args[1])
            compatible(a, b, name)
            return num(pick(a, b))
        if a.size == 0:
            return np.zeros((0, 0)), np.zeros((0, 0))
        d = dim_of(a, args, 2)
        filled = np.where(np.isnan(a), -np.inf if name == "max" else np.inf, a)
        i = np.expand_dims(argpick(filled, axis=d), d)
        return num(np.take_along_axis(a, i, d)), num(i + 1)


extremum("max", np.fmax, np.argmax, "Maximum")
extremum("min", np.fmin, np.argmin, "Minimum")


@builtin("sort", "sort(x, 'descend')", "Tri")
def _sort(it, args, nargout):
    desc = False
    for v in args[1:]:
        if isinstance(v, Char):
            word = v.text().lower()
            if word not in ("ascend", "descend"):
                raise MError("sort : le mot doit être 'ascend' ou 'descend'.")
            desc = word == "descend"
    rest = [v for v in args[1:] if not isinstance(v, Char)]
    if isinstance(args[0], Cell):                      # liste de textes : tri alphabétique
        flat = args[0].a.flatten(order="F")
        if not all(isinstance(c, Char) for c in flat):
            raise MError("sort : une cellule ne se trie que si elle ne contient que des textes.")
        order = sorted(range(len(flat)), key=lambda k: flat[k].text())
        if desc:
            order = order[::-1]
        out = np.empty(len(flat), dtype=object)
        for k, j in enumerate(order):
            out[k] = flat[j]
        shape = args[0].a.shape
        return Cell(out.reshape(shape, order="F")), num(np.array(order) + 1).reshape(shape, order="F")
    a = numeric(args[0])
    d = integer(rest[0]) - 1 if rest else (1 if a.shape[0] == 1 else 0)
    if d not in (0, 1):
        raise MError("sort : la dimension doit être 1 ou 2.")
    if desc:                                           # NaN en premier, égalités dans l'ordre d'origine
        flipped = np.flip(a, axis=d)
        i = np.flip(np.argsort(np.where(np.isnan(flipped), np.inf, flipped) if flipped.dtype.kind == "f" else flipped, axis=d, kind="stable"), axis=d)
        i = a.shape[d] - 1 - i
    else:
        i = np.argsort(a, axis=d, kind="stable")
    out = np.take_along_axis(a, i, d)
    return (Char(out) if isinstance(args[0], Char) else out), num(i + 1)


@builtin("find", "find(x, n)", "Indices des éléments non nuls")
def _find(it, args, nargout):
    a = numeric(args[0])
    k = np.flatnonzero(a.flatten(order="F"))
    if len(args) > 1:
        count = integer(args[1])
        last = len(args) > 2 and text_of(args[2]).lower() == "last"
        k = k[len(k) - count:] if last else k[:count]
    shape = (1, -1) if a.shape[0] == 1 else (-1, 1)
    if nargout >= 2:
        r = k % max(a.shape[0], 1)
        c = k // max(a.shape[0], 1)
        return num(r + 1).reshape(shape), num(c + 1).reshape(shape), a.flatten(order="F")[k].reshape(shape)
    return num(k + 1).reshape(shape)


@builtin("fliplr", "fliplr(x)", "Retourne les colonnes")
def _fliplr(it, a, n):
    return wrap_like(a[0], np.fliplr(raw(a[0])))


@builtin("flipud", "flipud(x)", "Retourne les lignes")
def _flipud(it, a, n):
    return wrap_like(a[0], np.flipud(raw(a[0])))


def raw(v):
    return v.a if isinstance(v, (Char, Cell)) else numeric(v) if not isinstance(v, np.ndarray) else v


def wrap_like(v, a):
    return type(v)(a) if isinstance(v, (Char, Cell)) else a


# ------------------------------------------------------------------ création
def shape_from(args):
    args = [a for a in args if not isinstance(a, Char)]
    if not args:
        dims = [1, 1]
    elif len(args) == 1 and numeric(args[0]).size > 1:
        dims = [int(x) for x in numeric(args[0]).flat]
    elif len(args) == 1:
        dims = [int(scalar(args[0]))] * 2
    else:
        dims = [int(scalar(x)) for x in args]
    if len(dims) > 2:
        raise MError("Seules les matrices à 2 dimensions sont prises en charge.")
    dims = [max(d, 0) for d in dims]
    limit(*dims)
    return tuple(dims)


def maker(name, func, doc):
    builtin(name, f"{name}(n, m)", doc)(lambda it, a, n: func(shape_from(a)))


maker("zeros", np.zeros, "Matrice de zéros")
maker("ones", np.ones, "Matrice de uns")
maker("eye", lambda s: np.eye(*s), "Matrice identité")
maker("rand", lambda s: np.random.random(s), "Aléatoire uniforme")
maker("randn", lambda s: np.random.standard_normal(s), "Aléatoire normal")
maker("nan", lambda s: np.full(s, np.nan), "Not a Number")
maker("NaN", lambda s: np.full(s, np.nan), "Not a Number")
maker("inf", lambda s: np.full(s, np.inf), "Infini")
maker("Inf", lambda s: np.full(s, np.inf), "Infini")
maker("true", lambda s: np.ones(s, bool), "Vrai")
maker("false", lambda s: np.zeros(s, bool), "Faux")


@builtin("randi", "randi(imax, n, m)", "Entiers aléatoires")
def _randi(it, args, nargout):
    r = numeric(args[0]).flatten()
    lo, hi = (1, r[0]) if r.size == 1 else (r[0], r[1])
    if hi < lo:
        raise MError("randi : intervalle vide.")
    return num(np.random.randint(int(lo), int(hi) + 1, shape_from(args[1:])))


@builtin("randperm", "randperm(n)", "Permutation aléatoire")
def _randperm(it, a, n):
    limit(integer(a[0]))
    return num(np.random.permutation(integer(a[0])) + 1)


for _n, _v, _d in [("pi", math.pi, "3.14159…"), ("e", math.e, "Nombre d'Euler"),
                   ("eps", np.finfo(float).eps, "Précision machine"), ("i", 1j, "Unité imaginaire"),
                   ("j", 1j, "Unité imaginaire")]:
    builtin(_n, _n, _d)(lambda it, a, n, v=_v: num(v))


@builtin("linspace", "linspace(a, b, n)", "n points régulièrement espacés")
def _linspace(it, a, n):
    count = int(scalar(a[2])) if len(a) > 2 else 100
    limit(count)
    return num(np.linspace(scalar(a[0]), scalar(a[1]), max(count, 0)))


@builtin("colon", "colon(a, b)", "Intervalle")
def _colon(it, a, n):
    lo, hi = scalar(a[0]), scalar(a[-1])
    step = scalar(a[1]) if len(a) == 3 else 1
    limit(int(abs((hi - lo) / step)) + 1)
    return num(np.arange(lo, hi + step * 1e-10, step))


@builtin("meshgrid", "[X, Y] = meshgrid(x, y)", "Grille 2D")
def _meshgrid(it, a, n):
    x = numeric(a[0]).flatten()
    y = numeric(a[1]).flatten() if len(a) > 1 else x
    limit(x.size, y.size)
    X, Y = np.meshgrid(x, y)
    return X, Y


@builtin("reshape", "reshape(x, n, m)", "Redimensionne")
def _reshape(it, args, nargout):
    a = raw(args[0])
    if len(args) == 2:
        dims = [int(v) for v in numeric(args[1]).flat]
    else:
        dims = [-1 if size_of(v) == (0, 0) else integer(v) for v in args[1:]]
    if len(dims) != 2:
        raise MError("reshape : donnez 2 dimensions.")
    try:
        return wrap_like(args[0], a.reshape(dims, order="F"))
    except ValueError:
        raise MError("reshape : le nombre d'éléments doit rester le même.")


@builtin("repmat", "repmat(x, n, m)", "Répète une matrice")
def _repmat(it, args, nargout):
    dims = shape_from(args[1:])
    a = raw(args[0])
    limit(a.size, *dims)
    return wrap_like(args[0], np.tile(a, dims))


@builtin("diag", "diag(x)", "Diagonale")
def _diag(it, a, n):
    x = numeric(a[0])
    k = integer(a[1]) if len(a) > 1 else 0
    if 1 in x.shape:
        limit(x.size + abs(k), x.size + abs(k))
        return num(np.diag(x.flatten(), k))
    return num(np.diag(x, k).reshape(-1, 1))


builtin("triu", "triu(A)", "Triangle supérieur")(
    lambda it, a, n: np.triu(numeric(a[0]), integer(a[1]) if len(a) > 1 else 0))
builtin("tril", "tril(A)", "Triangle inférieur")(
    lambda it, a, n: np.tril(numeric(a[0]), integer(a[1]) if len(a) > 1 else 0))


# ------------------------------------------------------------------ tailles et types
@builtin("size", "size(x, dim)", "Dimensions")
def _size(it, a, nargout):
    s = size_of(a[0])
    if len(a) > 1:
        d = integer(a[1])
        return num(s[d - 1] if d <= len(s) else 1)
    if nargout >= 2:
        return tuple(num(s[k] if k < len(s) else 1) for k in range(nargout))
    return num(list(s))


builtin("numel", "numel(x)", "Nombre d'éléments")(lambda it, a, n: num(int(np.prod(size_of(a[0])))))
builtin("length", "length(x)", "Plus grande dimension")(
    lambda it, a, n: num(max(size_of(a[0])) if np.prod(size_of(a[0])) else 0))
builtin("ndims", "ndims(x)", "Nombre de dimensions")(lambda it, a, n: num(2))


def test(name, func, doc):
    builtin(name, f"{name}(x)", doc)(lambda it, a, n: num(np.array(bool(func(a[0])))))


test("isempty", lambda v: 0 in size_of(v), "Vrai si vide")
test("isscalar", lambda v: size_of(v) == (1, 1), "Vrai si scalaire")
test("isvector", lambda v: 1 in size_of(v), "Vrai si vecteur")
test("ischar", lambda v: isinstance(v, Char), "Vrai si texte")
test("isnumeric", lambda v: isinstance(v, np.ndarray) and v.dtype != bool, "Vrai si numérique")
test("islogical", lambda v: isinstance(v, np.ndarray) and v.dtype == bool, "Vrai si booléen")
test("isreal", lambda v: not (isinstance(v, np.ndarray) and np.iscomplexobj(v)), "Vrai si réel")
test("iscell", lambda v: isinstance(v, Cell), "Vrai si cellules")
test("isstruct", lambda v: isinstance(v, Struct), "Vrai si structure")
builtin("class", "class(x)", "Type d'une valeur")(lambda it, a, n: Char.of(class_of(a[0])))


@builtin("isequal", "isequal(a, b)", "Égalité complète")
def _isequal(it, a, n):
    x, y = a[0], a[1]
    if isinstance(x, (np.ndarray, Char)) and isinstance(y, (np.ndarray, Char)):
        return num(np.array(bool(np.array_equal(numeric(x), numeric(y)))))
    return num(np.array(display(x) == display(y) and class_of(x) == class_of(y)))


# ------------------------------------------------------------------ algèbre linéaire et polynômes
def square(v):
    a = numeric(v)
    if a.shape[0] != a.shape[1]:
        raise MError("La matrice doit être carrée.")
    return a


def _det(it, a, n):
    """Déterminant par décomposition LU avec pivot partiel, comme MATLAB (det([2 1;1 3]) vaut exactement 5)."""
    m = np.array(square(a[0]), dtype=complex if np.iscomplexobj(a[0]) else float)
    size, sign, d = m.shape[0], 1.0, 1.0
    for k in range(size):
        p = k + int(np.argmax(np.abs(m[k:, k])))
        if m[p, k] == 0:
            return num(0.0)
        if p != k:
            m[[k, p]] = m[[p, k]]
            sign = -sign
        m[k + 1:, k + 1:] -= np.outer(m[k + 1:, k] / m[k, k], m[k, k + 1:])
        d = d * m[k, k]
    return num(sign * d)


builtin("det", "det(A)", "Déterminant")(_det)
builtin("rank", "rank(A)", "Rang")(lambda it, a, n: num(np.linalg.matrix_rank(numeric(a[0]))))
builtin("trace", "trace(A)", "Trace")(lambda it, a, n: num(np.trace(square(a[0]))))
@builtin("norm", "norm(x, p)", "Norme")
def _norm(it, a, n):
    x = numeric(a[0])
    vector = 1 in size_of(a[0])
    kind = 2
    if len(a) > 1:
        try:
            kind = scalar(a[1])
        except MError:
            kind = text_of(a[1]).strip().lower()
            if kind not in ("fro", "inf"):
                raise MError("norm : le type de norme doit être un nombre, 'fro' ou 'inf'.")
            kind = np.inf if kind == "inf" else "fro"
    if vector:
        x = x.flatten()
        if kind == "fro":
            kind = 2
    elif not (kind in (1, 2, "fro") or kind == np.inf):
        raise MError("norm : pour une matrice, p vaut 1, 2, Inf ou 'fro'.")
    return num(np.linalg.norm(x, kind))
builtin("dot", "dot(a, b)", "Produit scalaire")(
    lambda it, a, n: num(np.vdot(numeric(a[0]).flatten(), numeric(a[1]).flatten())))
builtin("cross", "cross(a, b)", "Produit vectoriel")(lambda it, a, n: num(np.cross(
    numeric(a[0]).flatten(), numeric(a[1]).flatten())).reshape(size_of(a[0])))
builtin("kron", "kron(A, B)", "Produit de Kronecker")(lambda it, a, n: np.kron(numeric(a[0]), numeric(a[1])))


@builtin("inv", "inv(A)", "Inverse")
def _inv(it, a, n):
    m = square(a[0])
    return solve(m, np.eye(m.shape[0]))


@builtin("eig", "[V, D] = eig(A)", "Valeurs et vecteurs propres")
def _eig(it, a, nargout):
    m = square(a[0])
    sym = np.allclose(m, m.T.conj())
    w, v = np.linalg.eigh(m) if sym else np.linalg.eig(m)
    if nargout >= 2:
        return num(v), num(np.diag(w))
    return num(w.reshape(-1, 1))


builtin("roots", "roots(p)", "Racines d'un polynôme")(
    lambda it, a, n: num(np.roots(numeric(a[0]).flatten()).reshape(-1, 1)))
builtin("poly", "poly(r)", "Polynôme à partir des racines")(
    lambda it, a, n: num(np.poly(numeric(a[0]).flatten())))
builtin("polyval", "polyval(p, x)", "Évalue un polynôme")(
    lambda it, a, n: num(np.polyval(numeric(a[0]).flatten(), numeric(a[1]))))
builtin("polyfit", "polyfit(x, y, n)", "Ajustement polynomial")(
    lambda it, a, n: num(np.polyfit(numeric(a[0]).flatten(), numeric(a[1]).flatten(), integer(a[2]))))
builtin("conv", "conv(a, b)", "Convolution / produit de polynômes")(
    lambda it, a, n: num(np.convolve(numeric(a[0]).flatten(), numeric(a[1]).flatten())))


@builtin("trapz", "trapz(x, y)", "Intégration numérique")
def _trapz(it, a, n):
    y = numeric(a[-1]).flatten()
    x = numeric(a[0]).flatten() if len(a) > 1 else np.arange(y.size, dtype=float)
    return num(np.sum((y[1:] + y[:-1]) * np.diff(x) / 2))


@builtin("diff", "diff(x)", "Différences successives")
def _diff(it, a, n):
    x = numeric(a[0])
    order = integer(a[1]) if len(a) > 1 else 1
    if not 0 <= order <= 1000:
        raise MError("diff : l'ordre doit être entre 0 et 1000.")
    return num(np.diff(x, order, axis=1 if x.shape[0] == 1 else 0))


@builtin("interp1", "interp1(x, y, xi)", "Interpolation linéaire")
def _interp1(it, a, n):
    x, y, xi = numeric(a[0]).flatten(), numeric(a[1]).flatten(), numeric(a[2])
    order = np.argsort(x)
    return num(np.interp(xi, x[order], y[order], left=np.nan, right=np.nan))


# ------------------------------------------------------------------ texte
ESCAPES = {"n": "\n", "t": "\t", "\\": "\\", "r": "\r", "'": "'", '"': '"'}


def unescape(s):
    return re.sub(r"\\(.)", lambda m: ESCAPES.get(m.group(1), m.group(0)), s)


SPEC = re.compile(r"%%|%[-+ #0]*(\*|\d+)?(\.(\*|\d+))?[diufFeEgGxXocs]")


def format_text(fmt, args):
    fmt = unescape(fmt)
    if any(len(n) > 4 for m in SPEC.finditer(fmt) for n in re.findall(r"\d+", m.group(0))):
        raise MError("Format refusé : largeur ou précision trop grande.")
    values = []
    for v in args:
        if isinstance(v, Char):
            values.append(v.text())
        elif isinstance(v, Cell):
            raise MError("fprintf/sprintf n'acceptent pas les tableaux de cellules.")
        else:
            values.extend(numeric(v).flatten(order="F").real.tolist())
    specs = [m for m in SPEC.finditer(fmt) if m.group(0) != "%%"]
    out, k = [], 0
    while True:
        pos, stopped = 0, False
        for m in SPEC.finditer(fmt):
            out.append(fmt[pos:m.start()])
            pos = m.end()
            spec = m.group(0)
            if spec == "%%":
                out.append("%")
                continue
            if k >= len(values):
                if args:
                    stopped = True
                    break
                continue
            while "*" in spec and k < len(values):
                spec = spec.replace("*", str(int(values[k])), 1)
                k += 1
            v = values[k]
            k += 1
            conv = spec[-1]
            if conv == "s":
                out.append(spec % (v if isinstance(v, str) else fmt_scalar(v)))
            elif isinstance(v, str):
                out.append((spec[:-1] + "s") % v)
            elif conv == "c":
                out.append(spec % int(v))
            elif conv in "diuxXo":
                if math.isfinite(v) and v == int(v):
                    out.append(spec.replace("u", "d") % int(v))
                else:
                    flags = spec[:-1].split(".")[0]
                    out.append((flags + "s") % fmt_scalar(v))
            elif math.isfinite(v):
                out.append(spec % v)
            else:                                  # Matlab écrit NaN et Inf, Python écrirait nan et inf
                word = "NaN" if v != v else ("-Inf" if v < 0 else "+Inf" if "+" in spec else "Inf")
                out.append((re.sub(r"[+ 0#]|\.\d+", "", spec[:-1]) + "s") % word)
        if not stopped:
            out.append(fmt[pos:])
        if stopped or not specs or k >= len(values):
            return "".join(out)


@builtin("disp", "disp(x)", "Affiche une valeur")
def _disp(it, a, n):
    if len(a) != 1:
        raise MError("disp attend un seul argument.")
    if 0 not in size_of(a[0]):
        it.write(display(a[0], None, it.long, it.compact) + "\n")


@builtin("fprintf", "fprintf('format\\n', …)", "Affichage formaté")
def _fprintf(it, a, n):
    if a and not isinstance(a[0], Char) and size_of(a[0]) == (1, 1) and len(a) > 1:
        a = a[1:]
    it.write(format_text(text_of(a[0], "Le format"), a[1:]))


builtin("sprintf", "sprintf('format', …)", "Texte formaté")(
    lambda it, a, n: Char.of(format_text(text_of(a[0], "Le format"), a[1:])))


@builtin("num2str", "num2str(x)", "Nombre vers texte")
def _num2str(it, a, n):
    if isinstance(a[0], Char):
        return a[0]
    if len(a) > 1 and isinstance(a[1], Char):
        return Char.of(format_text(a[1].text(), [a[0]]))
    prec = integer(a[1]) if len(a) > 1 else None
    if numeric(a[0]).size > 100_000:
        raise MError("num2str : tableau trop grand à convertir en texte.")
    if prec is not None and not 0 <= prec <= 100:
        raise MError("num2str : la précision doit être entre 0 et 100.")

    def f(x):
        if x.imag != 0:
            return f(x.real + 0j) + ("+" if x.imag >= 0 else "-") + f(abs(x.imag) + 0j) + "i"
        x = x.real
        if math.isfinite(x) and x == int(x) and not prec:
            return str(int(x))
        s = f"{x:.{prec or 5}g}" if math.isfinite(x) else fmt_scalar(x)
        return s

    rows = ["  ".join(f(complex(x)) for x in row) for row in numeric(a[0])]
    w = max((len(r) for r in rows), default=0)
    return Char.of(rows[0]) if len(rows) == 1 else Char([[ord(c) for c in r.rjust(w)] for r in rows])


builtin("int2str", "int2str(x)", "Entier vers texte")(
    lambda it, a, n: _num2str(it, [num(np.round(numeric(a[0])))], n))
builtin("mat2str", "mat2str(A)", "Matrice vers texte")(lambda it, a, n: Char.of(
    "[" + ";".join(" ".join(fmt_scalar(x, True) for x in r) for r in numeric(a[0])) + "]"))


@builtin("str2num", "str2num(s)", "Texte vers nombre")
def _str2num(it, a, n):
    from .analyse import parse
    text = text_of(a[0]).strip()
    try:
        float(text.replace("Inf", "inf"))
        return num(float(text.replace("Inf", "inf")))
    except ValueError:
        pass
    try:
        body, _ = parse("ans__ = [" + text + "];")
        it.exec_block(body)
        return it.scope.vars.pop("ans__")
    except Exception:
        return num(np.nan)


@builtin("str2double", "str2double(s)", "Texte vers nombre")
def _str2double(it, a, n):
    try:
        return num(float(text_of(a[0]).strip().replace("Inf", "inf")))
    except (ValueError, MError):
        return num(np.nan)


def string_map(name, func, doc):
    def f(it, a, n):
        if isinstance(a[0], Cell):
            out = Cell(a[0].a.copy())
            for i in np.ndindex(out.a.shape):
                out.a[i] = Char.of(func(text_of(out.a[i])))
            return out
        return Char.of(func(text_of(a[0]))) if isinstance(a[0], Char) else a[0]
    builtin(name, f"{name}(s)", doc)(f)


string_map("upper", str.upper, "Majuscules")
string_map("lower", str.lower, "Minuscules")
string_map("strtrim", str.strip, "Supprime les espaces aux extrémités")


def string_test(name, func, doc):
    builtin(name, f"{name}(a, b)", doc)(lambda it, a, n: num(np.array(
        isinstance(a[0], Char) and isinstance(a[1], Char) and func(a[0].text(), a[1].text()))))


string_test("strcmp", lambda x, y: x == y, "Compare deux textes")
string_test("strcmpi", lambda x, y: x.lower() == y.lower(), "Compare sans la casse")
builtin("strcat", "strcat(a, b, …)", "Concatène des textes")(
    lambda it, a, n: Char.of("".join(text_of(v).rstrip() for v in a)))
builtin("strrep", "strrep(s, ancien, nouveau)", "Remplace du texte")(
    lambda it, a, n: Char.of(text_of(a[0]).replace(text_of(a[1]), text_of(a[2]))))
builtin("blanks", "blanks(n)", "Espaces")(lambda it, a, n: Char.of(" " * integer(a[0])))


@builtin("strfind", "strfind(s, motif)", "Positions d'un motif")
def _strfind(it, a, n):
    s, p = text_of(a[0]), text_of(a[1])
    return num([i + 1 for i in range(len(s)) if p and s.startswith(p, i)]).reshape(1, -1)


@builtin("strsplit", "strsplit(s, sep)", "Découpe un texte")
def _strsplit(it, a, n):
    parts = text_of(a[0]).split(unescape(text_of(a[1])) if len(a) > 1 else " ")
    c = Cell.empty(1, len(parts))
    for i, p in enumerate(parts):
        c.a[0, i] = Char.of(p)
    return c


# ------------------------------------------------------------------ cellules, structures, fonctions
builtin("cell", "cell(n, m)", "Tableau de cellules vide")(lambda it, a, n: Cell.empty(*shape_from(a)))


@builtin("struct", "struct('champ', valeur)", "Crée une structure")
def _struct(it, a, n):
    if len(a) % 2:
        raise MError("struct attend des paires nom/valeur.")
    pairs = [(text_of(a[i]), a[i + 1]) for i in range(0, len(a), 2)]
    # struct('nom', {v1, v2}) fabrique un tableau de structures
    sizes = {v.a.shape for _, v in pairs if type(v) is Cell and v.a.size != 1}
    if len(sizes) > 1:
        raise MError("struct : les tableaux de cellules doivent avoir la même taille.")
    shape = sizes.pop() if sizes else (1, 1)
    out = np.empty(shape, dtype=object)
    for index in np.ndindex(shape):
        out[index] = Struct({k: (v.a[index] if v.a.size != 1 else v.a.flat[0]) if type(v) is Cell else v for k, v in pairs})
    return out[0, 0] if out.size == 1 else StructArray(out)


@builtin("fieldnames", "fieldnames(s)", "Noms des champs")
def _fieldnames(it, a, n):
    if not isinstance(a[0], Struct):
        raise MError("fieldnames attend une structure.")
    c = Cell.empty(len(a[0].f), 1)
    for i, k in enumerate(a[0].f):
        c.a[i, 0] = Char.of(k)
    return c


@builtin("isfield", "isfield(s, 'nom')", "Le champ existe ?")
def _isfield(it, a, n):
    has = lambda name: isinstance(a[0], Struct) and name in a[0].f
    if isinstance(a[1], Cell):
        return num(np.array([[isinstance(v, Char) and has(v.text()) for v in a[1].a.flat]], dtype=float).reshape(a[1].a.shape))
    return num(np.array(has(text_of(a[1]))))
builtin("feval", "feval(f, x)", "Évalue une fonction")(lambda it, a, n: tuple(it.call(a[0], a[1:], n)))


@builtin("arrayfun", "arrayfun(f, x)", "Applique f à chaque élément")
def _arrayfun(it, a, n):
    a = list(a)
    uniform, handler = True, None
    while len(a) >= 3 and isinstance(a[-2], Char) and a[-2].text().lower() in ("uniformoutput", "errorhandler"):
        if a[-2].text().lower() == "uniformoutput":
            uniform = truth(a[-1])
        else:
            handler = a[-1]
        a = a[:-2]
    func = Func(name=a[0].text()) if isinstance(a[0], Char) else a[0]
    arrays = [numeric(v) if not isinstance(v, Cell) else v.a for v in a[1:]]
    shape = arrays[0].shape
    if any(x.shape != shape for x in arrays):
        raise MError("arrayfun : les tableaux doivent avoir la même taille.")
    nout = max(n, 1)
    outs = [Cell.empty(*shape) for _ in range(nout)]
    for idx in np.ndindex(shape):
        if it.stop:
            raise KeyboardInterrupt
        args = [num(x[idx]) if x.dtype != object else x[idx] for x in arrays]
        r = it.call(func, args, nout)
        if not r or len(r) < nout:
            raise MError("arrayfun : la fonction ne retourne pas assez de valeurs.")
        for k in range(nout):
            outs[k].a[idx] = r[k]
    if not uniform:
        return tuple(outs) if nout > 1 else outs[0]
    res = []
    for o in outs:
        if any(not isinstance(v, np.ndarray) or v.size != 1 for v in o.a.flat):
            raise MError("arrayfun : résultat non scalaire ; ajoutez 'UniformOutput', false.")
        res.append(num(np.array([v.flat[0] for v in o.a.flat]).reshape(shape)) if o.a.size else np.zeros(shape))
    return tuple(res) if nout > 1 else res[0]


@builtin("integral", "integral(f, a, b)", "Intégrale d'une fonction")
def _integral(it, a, n):
    from scipy.integrate import quad
    return num(quad(lambda x: float(numeric(it.call(a[0], [num(x)])[0]).flat[0].real),
                    scalar(a[1]), scalar(a[2]))[0])


@builtin("fzero", "fzero(f, x0)", "Zéro d'une fonction")
def _fzero(it, a, n):
    from scipy.optimize import fsolve, brentq
    f = lambda x: float(numeric(it.call(a[0], [num(x)])[0]).flat[0].real)
    x0 = numeric(a[1]).flatten()
    if x0.size == 2:
        return num(brentq(f, x0[0], x0[1]))
    sol, _, ok, _ = fsolve(lambda v: [f(v[0])], [x0[0]], full_output=True)
    if ok != 1:
        raise MError("fzero : aucun zéro trouvé près de ce point de départ.")
    return num(sol[0])


# ------------------------------------------------------------------ session
@builtin("input", "x = input('message')", "Demande une saisie")
def _input(it, a, n):
    prompt = unescape(text_of(a[0])) if a else ""
    answer = it.read(prompt)
    if len(a) > 1:
        return Char.of(answer)
    if not answer.strip():
        return np.zeros((0, 0))
    from .analyse import Parser
    p = Parser(answer)
    e = p.expr()
    p.skip_separators()
    if p.cur.kind != "eof":
        raise MError("Saisie invalide.")
    return it.eval(e)


@builtin("error", "error('message %d', x)", "Déclenche une erreur")
def _error(it, a, n):
    first, identifier = text_of(a[0]), ""
    if len(a) > 1 and ":" in first and " " not in first:
        identifier, a = first, a[1:]
        first = text_of(a[0])
    e = MError(format_text(first, a[1:]) if len(a) > 1 else unescape(first))
    e.identifier = identifier
    raise e


builtin("warning", "warning('message')", "Affiche un avertissement")(
    lambda it, a, n: it.write("Attention : " + format_text(text_of(a[0]), a[1:]) + "\n"))
builtin("clc", "clc", "Efface la fenêtre de commande")(lambda it, a, n: it.on_clc())


@builtin("clear", "clear x y", "Supprime des variables")
def _clear(it, a, n):
    names = [text_of(v) for v in a]
    if not names or names[0] in ("all", "variables"):
        it.scope.vars.clear()
        it.global_vars.clear()
        it.scope.globals.clear()
    for k in names:
        it.scope.vars.pop(k, None)


@builtin("format", "format long | short | long e | short g | bank | rat | hex | + | compact | loose")
def _format(it, a, n):
    words = [text_of(w).lower() for w in a]
    if not words:
        it.long, it.compact = "short", False
        return
    for word in words:
        if word in ("compact", "loose"):
            it.compact = word == "compact"
    kinds = [w for w in words if w not in ("compact", "loose")]
    if not kinds:
        return
    table = {"short": "short", "long": "long", "shorte": "short e", "longe": "long e", "shortg": "short g",
             "longg": "long g", "bank": "bank", "rat": "rat", "hex": "hex", "+": "+"}
    name = table.get("".join(kinds), " ".join(kinds))
    if name not in FORMATS:
        raise MError(f"Format « {name} » inconnu. Choix : short, long, short e, long e, short g, long g, bank, rat, hex, +, compact, loose.")
    it.long = name


@builtin("who", "who", "Liste des variables")
def _who(it, a, n):
    it.write("Variables :  " + "  ".join(sorted(it.scope.vars)) + "\n")


@builtin("whos", "whos", "Détail des variables")
def _whos(it, a, n):
    it.write(f"{'Nom':<16}{'Taille':<12}{'Classe'}\n")
    for k in sorted(it.scope.vars):
        v = it.scope.vars[k]
        s = size_of(v)
        it.write(f"{k:<16}{f'{s[0]}x{s[1]}':<12}{class_of(v)}\n")


@builtin("exist", "exist('nom')", "Le nom existe ?")
def _exist(it, a, n):
    name = text_of(a[0])
    if it.lookup(name) is not None:
        return num(1)
    if os.path.isfile(os.path.join(it.cwd, name if name.endswith(".m") else name + ".m")):
        return num(2)
    return num(5 if name in it.builtins else 0)


builtin("pwd", "pwd", "Dossier courant")(lambda it, a, n: Char.of(it.cwd))


@builtin("cd", "cd dossier", "Change de dossier")
def _cd(it, a, n):
    if not a:
        return Char.of(it.cwd)
    path = os.path.abspath(os.path.join(it.cwd, os.path.expanduser(" ".join(text_of(v) for v in a))))
    if not os.path.isdir(path):
        raise MError(f"Dossier introuvable : {path}")
    it.cwd = path


@builtin("ls", "ls", "Contenu du dossier")
@builtin("dir", "dir", "Contenu du dossier")
def _ls(it, a, n):
    it.write("  ".join(sorted(os.listdir(it.cwd))) + "\n")


builtin("tic", "tic", "Démarre le chronomètre")(lambda it, a, n: setattr(it, "tic_time", time.perf_counter()))


@builtin("toc", "toc", "Temps écoulé")
def _toc(it, a, n):
    if it.tic_time is None:
        raise MError("Appelez « tic » avant « toc ».")
    dt = time.perf_counter() - it.tic_time
    if n:
        return num(dt)
    it.write(f"Temps écoulé : {dt:.6f} secondes.\n")


@builtin("pause", "pause(secondes)", "Attend")
def _pause(it, a, n):
    end = time.time() + (scalar(a[0]) if a else 0)
    while time.time() < end:
        if it.stop:
            raise KeyboardInterrupt
        time.sleep(0.05)


@builtin("edit", "edit fichier", "Ouvre un fichier dans l'éditeur")
def _edit(it, a, n):
    name = " ".join(text_of(v) for v in a).strip().strip('"')
    if not name:
        it.on_edit("")
        return
    path = os.path.abspath(os.path.join(it.cwd, name if name.lower().endswith(".m") else name + ".m"))
    it.on_edit(path)


@builtin("run", "run('chemin/fichier.m')", "Exécute un script à partir de son chemin")
def _run(it, a, n):
    name = text_of(a[0]).strip().strip('"')
    path = os.path.abspath(os.path.join(it.cwd, name if name.lower().endswith(".m") else name + ".m"))
    if not os.path.isfile(path):
        raise MError(f"Fichier introuvable : {path}")
    it.call_file(os.path.basename(path)[:-2], path, [], 0)


# ------------------------------------------------------------------ compléments (1.2)
@builtin("magic", "magic(n)", "Carré magique n x n")
def _magic(it, a, nargout):
    n = integer(a[0])
    if n < 1:
        return np.zeros((0, 0))
    limit(n, n)
    if n % 2:
        i, j = np.indices((n, n)) + 1
        return num(n * np.mod(i + j - (n + 3) // 2, n) + np.mod(i + 2 * j - 2, n) + 1)
    if n % 4 == 0:
        i, j = np.indices((n, n)) + 1
        m = np.arange(1, n * n + 1).reshape(n, n)
        mask = ((i % 4) // 2) == ((j % 4) // 2)
        m[mask] = n * n + 1 - m[mask]
        return num(m)
    if n == 2:
        return num([[4, 3], [1, 2]])
    h = n // 2
    base = _magic(it, [num(h)], 1)
    m = np.block([[base, base + 2 * h * h], [base + 3 * h * h, base + h * h]])
    k = (n - 2) // 4
    cols = list(range(k)) + list(range(n - k + 1, n))
    m[:, cols] = np.vstack((m[h:, cols], m[:h, cols]))
    for col in (0, k):
        m[[h // 2, h // 2 + h], col] = m[[h // 2 + h, h // 2], col]
    return m


builtin("nnz", "nnz(x)", "Nombre d'éléments non nuls")(lambda it, a, n: num(np.count_nonzero(numeric(a[0]))))
builtin("isrow", "isrow(x)", "Vrai si vecteur ligne")(lambda it, a, n: num(np.array(size_of(a[0])[0] == 1)))
builtin("iscolumn", "iscolumn(x)", "Vrai si vecteur colonne")(lambda it, a, n: num(np.array(size_of(a[0])[1] == 1)))


@builtin("cellfun", "cellfun(f, c)", "Applique f à chaque cellule")
def _cellfun(it, args, nargout):
    uniform = True
    if len(args) >= 4 and isinstance(args[-2], Char) and args[-2].text().lower() == "uniformoutput":
        uniform, args = truth(args[-1]), args[:-2]
    func, cells = args[0], args[1:]
    if not cells or any(not isinstance(c, Cell) for c in cells):
        raise MError("cellfun attend un ou plusieurs tableaux de cellules.")
    shape = cells[0].a.shape
    if any(c.a.shape != shape for c in cells):
        raise MError("cellfun : les tableaux de cellules doivent avoir la même taille.")
    if isinstance(func, Char):
        func = Func(name=func.text())
    out = Cell.empty(*shape)
    for idx in np.ndindex(shape):
        if it.stop:
            raise KeyboardInterrupt
        result = it.call(func, [c.a[idx] for c in cells], 1)
        if not result:
            raise MError("cellfun : la fonction ne retourne rien.")
        out.a[idx] = result[0]
    if not uniform:
        return out
    if any(not isinstance(v, np.ndarray) or v.size != 1 for v in out.a.flat):
        raise MError("cellfun : résultat non scalaire ; ajoutez 'UniformOutput', false.")
    if not out.a.size:
        return np.zeros(shape)
    return num(np.array([v.flat[0] for v in out.a.flat]).reshape(shape))


@builtin("num2cell", "num2cell(A)", "Matrice vers cellules")
def _num2cell(it, a, n):
    x = numeric(a[0])
    out = Cell.empty(*x.shape)
    for i in np.ndindex(x.shape):
        out.a[i] = num(x[i])
    return out


@builtin("cell2mat", "cell2mat(c)", "Cellules vers matrice")
def _cell2mat(it, a, n):
    if not isinstance(a[0], Cell):
        raise MError("cell2mat attend un tableau de cellules.")
    return concat([list(row) for row in a[0].a])


@builtin("mode", "mode(x)", "Valeur la plus fréquente")
def _mode(it, a, n):
    x = numeric(a[0])

    def one(v):
        values, counts = np.unique(v, return_counts=True)
        return values[np.argmax(counts)] if values.size else np.nan

    if 1 in x.shape or not x.size:
        return num(one(x.flatten()))
    return num([one(col) for col in x.T])


@builtin("nchoosek", "nchoosek(n, k)", "Combinaisons")
def _nchoosek(it, a, nargout):
    n, k = integer(a[0]), integer(a[1])
    if not 0 <= k <= n <= 1000:
        raise MError("nchoosek attend 0 <= k <= n <= 1000.")
    return num(float(math.comb(n, k)))


@builtin("ismember", "ismember(x, ensemble)", "Appartenance")
def _ismember(it, a, n):
    if len(a) > 2 and isinstance(a[2], Char) and a[2].text().lower() == "rows":
        x, y = numeric(a[0]), numeric(a[1])
        rows = [tuple(r) for r in y]
        loc = np.array([[rows.index(tuple(r)) + 1 if tuple(r) in rows else 0] for r in x], dtype=float)
        return num(loc > 0), loc
    if n >= 2 and not isinstance(a[1], Cell):
        x, y = numeric(a[0]), numeric(a[1]).flatten()
        loc = np.zeros(x.shape)
        for idx in np.ndindex(x.shape):
            hit = np.flatnonzero(y == x[idx])
            loc[idx] = hit[0] + 1 if hit.size else 0
        return num(loc > 0), loc
    if isinstance(a[1], Cell):
        names = {v.text() for v in a[1].a.flat if isinstance(v, Char)}
        return num(np.array(text_of(a[0]) in names))
    return num(np.isin(numeric(a[0]), numeric(a[1])))


def set_function(name, func, doc):
    builtin(name, f"{name}(a, b)", doc)(
        lambda it, a, n: num(func(numeric(a[0]).flatten(), numeric(a[1]).flatten())).reshape(1, -1))


set_function("union", np.union1d, "Réunion")
set_function("intersect", np.intersect1d, "Intersection")
set_function("setdiff", np.setdiff1d, "Différence d'ensembles")
builtin("strjoin", "strjoin(c, sep)", "Assemble des textes")(
    lambda it, a, n: Char.of((unescape(text_of(a[1])) if len(a) > 1 else " ").join(text_of(v) for v in a[0].a.flat)))
builtin("startsWith", "startsWith(s, motif)", "Commence par")(
    lambda it, a, n: num(np.array(text_of(a[0]).startswith(text_of(a[1])))))
builtin("endsWith", "endsWith(s, motif)", "Finit par")(
    lambda it, a, n: num(np.array(text_of(a[0]).endswith(text_of(a[1])))))
builtin("contains", "contains(s, motif)", "Contient")(
    lambda it, a, n: num(np.array(text_of(a[1]) in text_of(a[0]))))


def mat_path(it, args):
    name = text_of(args[0]) if args else "matlab.mat"
    if not name.lower().endswith(".mat"):
        name += ".mat"
    return os.path.abspath(os.path.join(it.cwd, name))


@builtin("save", "save fichier x y", "Enregistre des variables (.mat)")
def _save(it, args, nargout):
    from scipy.io import savemat
    wanted = [text_of(v) for v in args[1:]]
    data, skipped = {}, []
    for name in wanted or sorted(it.scope.vars):
        v = it.lookup(name)
        if v is None:
            raise MError(f"save : la variable « {name} » n'existe pas.")
        if isinstance(v, np.ndarray):
            data[name] = v
        elif isinstance(v, Char) and v.a.shape[0] <= 1:
            data[name] = v.text()
        else:
            skipped.append(name)
    if skipped:
        it.write("Attention : non enregistrées (cellules, structures, fonctions) : " + ", ".join(skipped) + "\n")
    if not data:
        raise MError("save : aucune variable à enregistrer.")
    path = mat_path(it, args)
    check_write(path)
    ours = getattr(it, "saved_files", set())      # créés pendant cette séance : pas de question répétée
    if os.path.exists(path) and path not in ours:
        answer = it.read(f"Le fichier « {os.path.basename(path)} » existe déjà. Le remplacer ? (o/n) ")
        if str(answer).strip().lower() not in ("o", "oui", "y", "yes"):
            it.write("Enregistrement annulé : le fichier existant est conservé.\n")
            return
    savemat(path, data)
    it.saved_files = ours | {path}


@builtin("load", "load fichier", "Recharge des variables (.mat)")
def _load(it, args, nargout):
    from scipy.io import loadmat
    path = mat_path(it, args)
    if not os.path.isfile(path):
        raise MError(f"load : fichier introuvable : {path}")
    wanted = [text_of(v) for v in args[1:]]
    for name, v in loadmat(path).items():
        if name.startswith("__") or (wanted and name not in wanted):
            continue
        if v.dtype.kind == "U" and v.size <= 1:
            it.store(name, Char.of("".join(v.flat)))
        elif v.ndim == 2 and v.dtype.kind in "fiubc":
            limit(*v.shape)
            it.store(name, cast_int(v, v.dtype) if v.dtype.kind in "iu" and v.dtype.itemsize < 8 else
                         num(v != 0 if v.dtype == bool else v.astype(complex if v.dtype.kind == "c" else float)))
        else:
            it.write(f"Attention : « {name} » ignorée (type non pris en charge).\n")


# ------------------------------------------------------------------ graphiques
RENDER_DPI = 200                      # l'image envoyée à l'écran fait deux fois la taille affichée (100 dpi)
FOND_FIGURE = "#ffffff"               # fond des figures : blanc, identique à celui des fichiers enregistrés
PARULA = [(0.2422, 0.1504, 0.6603), (0.2810, 0.3228, 0.9579), (0.1786, 0.5289, 0.9682), (0.0689, 0.6948, 0.8394),
          (0.2161, 0.7843, 0.5923), (0.6720, 0.7793, 0.2227), (0.9970, 0.7659, 0.2199), (0.9769, 0.9839, 0.0805)]
_STYLE_OK = []


def jet_colors(m):
    """Palette jet(m) calculée comme le fait jet.m de Matlab."""
    n = int(np.ceil(m / 4))
    u = np.concatenate([np.arange(1, n + 1) / n, np.ones(max(n - 1, 0)), np.arange(n, 0, -1) / n])
    g = int(np.ceil(n / 2)) - (1 if m % 4 == 1 else 0) + np.arange(1, len(u) + 1)
    r, b = g + n, g - n
    g, r, b = g[g <= m], r[r <= m], b[b >= 1]
    J = np.zeros((m, 3))
    J[r - 1, 0] = u[:len(r)]
    J[g - 1, 1] = u[:len(g)]
    J[b - 1, 2] = u[len(u) - len(b):]
    return J


def style_matlab():
    """Style graphique propre à MiniLab (les commandes restent celles de Matlab) : palette validée
    daltoniens, axes ouverts, grille en filet, traits de 2 px, légende sans cadre."""
    if _STYLE_OK:
        return
    import matplotlib
    from matplotlib.colors import LinearSegmentedColormap, ListedColormap
    encre, discret, filet, axe = "#1c2330", "#5d6a80", "#e7ebf2", "#c2c9d6"
    matplotlib.rcParams.update({
        "axes.prop_cycle": matplotlib.cycler(color=["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]),
        "figure.facecolor": FOND_FIGURE, "axes.facecolor": "white", "savefig.facecolor": "white",
        "axes.edgecolor": axe, "axes.linewidth": 0.9, "axes.labelcolor": discret, "text.color": encre,
        "xtick.color": discret, "ytick.color": discret, "xtick.direction": "out", "ytick.direction": "out",
        "xtick.top": False, "ytick.right": False, "xtick.major.size": 4, "ytick.major.size": 4,
        "xtick.major.width": 0.9, "ytick.major.width": 0.9, "xtick.minor.visible": False,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": filet, "grid.alpha": 1.0, "grid.linewidth": 0.8, "grid.linestyle": "-",
        "axes.axisbelow": True, "axes.autolimit_mode": "round_numbers", "axes.xmargin": 0, "axes.ymargin": 0.03,
        "axes.titleweight": "bold", "axes.titlesize": 12, "axes.titlelocation": "left", "axes.labelsize": 10, "axes.titlepad": 12,
        "font.size": 10, "font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Helvetica", "Arial", "Liberation Sans", "DejaVu Sans"],
        "lines.linewidth": 2, "lines.markersize": 7, "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
        "legend.frameon": False, "legend.fontsize": 9.5, "legend.borderpad": 0.4, "legend.labelcolor": encre,
        "image.cmap": "parula", "figure.dpi": 100, "patch.linewidth": 0.8, "axes.unicode_minus": True,
    })
    for axe in "xyz":                                   # panneaux des graphiques 3D : blancs comme dans Matlab
        try:
            matplotlib.rcParams[f"axes3d.{axe}axis.panecolor"] = (1, 1, 1, 0)
        except Exception:
            pass
    from matplotlib.ticker import ScalarFormatter
    appel = ScalarFormatter.__call__

    def sans_zeros(self, x, pos=None):                  # graduations « 0.5 » et non « 0.50 », comme Matlab
        texte = appel(self, x, pos)
        if "." in texte and "e" not in texte.lower() and "×" not in texte:
            texte = texte.rstrip("0").rstrip(".")
        return "0" if texte in ("−0", "-0") else texte
    ScalarFormatter.__call__ = sans_zeros
    parula = LinearSegmentedColormap.from_list("parula", PARULA, N=256)
    for name, cmap in (("parula", parula), ("jet", ListedColormap(jet_colors(256), name="jet"))):
        try:
            matplotlib.colormaps.register(cmap, name=name, force=True)
        except Exception:
            pass
    _STYLE_OK.append(True)


class Figures:
    """Figures matplotlib rendues en images PNG."""

    def __init__(self):
        self.figs, self.current, self.dirty, self.holding = {}, None, set(), set()
        self.handles = {}                      # identifiants numériques des objets graphiques (plot, gca…)

    def handle(self, obj):
        for key, value in self.handles.items():
            if value is obj:
                return key
        key = 100001.0 + len(self.handles)
        self.handles[key] = obj
        return key

    def plt(self):
        try:
            from matplotlib.figure import Figure
        except ImportError:
            raise MError("Les graphiques nécessitent matplotlib (pip install matplotlib).")
        style_matlab()
        return Figure

    def figure(self, n=None):
        if n is None:
            n = max(self.figs, default=0) + 1
        if n not in self.figs:
            if len(self.figs) >= 20:
                raise MError("Trop de figures ouvertes (20) : utilisez « close all ».")
            self.figs[n] = self.plt()(figsize=(6.4, 4.8), dpi=100)
            self.dirty.add(n)
        self.current = n
        return self.figs[n]

    def axes(self, fresh=False):
        fig = self.figs[self.current] if self.current in self.figs else self.figure(1)
        ax = fig.gca()
        if fresh and self.current not in self.holding and (ax.lines or ax.collections or ax.patches):
            ax.clear()
        self.dirty.add(self.current)
        return ax

    def close(self, n=None):
        if n == "all":
            self.figs.clear()
            self.handles.clear()
            self.holding.clear()
            self.current = None
        else:
            self.figs.pop(n or self.current, None)
            self.holding.discard(n or self.current)
            self.current = max(self.figs, default=None)

    def render(self):
        out = []
        for n in sorted(self.dirty):
            if n in self.figs:
                buf = io.BytesIO()
                self.figs[n].tight_layout()
                self.figs[n].savefig(buf, format="png", dpi=RENDER_DPI, facecolor=FOND_FIGURE)   # 2 × la taille affichée : net sur les écrans Retina
                out.append((n, base64.b64encode(buf.getvalue()).decode()))
        self.dirty.clear()
        return out


# une seule classe de caractères : avec des variantes qui se recouvrent, une longue chaîne de tirets bloquait MiniLab
STYLE = re.compile(r"^[-:rgbcmykwo+*.xsd^v<>ph]+$")
PROPS = {"linewidth": "linewidth", "markersize": "markersize", "color": "color", "linestyle": "linestyle"}


def parse_style(s):
    kw = {}
    line = re.search(r"--|-\.|:|-", s)
    rest = s.replace(line.group(0), "", 1) if line else s
    for c in rest:
        if c in "rgbcmykw":
            kw["color"] = c
        else:
            kw["marker"] = {"d": "D", "p": "p", "h": "h"}.get(c, c)
    if line:
        kw["linestyle"] = line.group(0)
    elif "marker" in kw:
        kw["linestyle"] = "none"
    return kw


def plotter(name, method, doc, logs=()):
    def f(it, args, nargout):
        ax = it.figures.axes(fresh=True)
        before = len(ax.lines)
        series, props, i = [], {}, 0
        while i < len(args):
            v = args[i]
            if isinstance(v, Char):
                if v.text().lower() in PROPS and i + 1 < len(args):
                    value = args[i + 1]
                    key = PROPS[v.text().lower()]
                    props[key] = value.text() if isinstance(value, Char) else \
                        tuple(numeric(value).flat) if key == "color" else scalar(value)
                    i += 2
                    continue
                if not series or not STYLE.match(v.text()):
                    raise MError(f"{name} : style de tracé invalide « {v.text()} ».")
                series[-1][2].update(parse_style(v.text()))
                i += 1
                continue
            if i + 1 < len(args) and not isinstance(args[i + 1], Char):
                series.append((numeric(v), numeric(args[i + 1]), {}))
                i += 2
            else:
                y = numeric(v)
                n = y.size if 1 in y.shape else y.shape[0]
                series.append((np.arange(1, n + 1), y, {}))
                i += 1
        if not series:
            raise MError(f"{name} attend des données à tracer.")
        for x, y, kw in series:
            x = x.flatten() if 1 in x.shape or x.ndim == 1 else x
            y = y.flatten() if 1 in y.shape else y
            if len(x) != len(y) and y.ndim == 2 and len(x) == y.shape[1]:
                y = y.T
            if len(x) != len(y):
                raise MError(f"{name} : x et y doivent avoir la même longueur ({len(x)} et {len(y)}).")
            options = {**kw, **props}
            if method == "scatter":
                options = {k: v for k, v in options.items() if k in ("color", "marker")}
            if method == "stem":
                ax.stem(x, y)
            else:
                getattr(ax, method)(x, y, **options)
        for axis in logs:
            getattr(ax, f"set_{axis}scale")("log")
        if nargout and method == "plot":
            return [num(np.array([[it.figures.handle(line) for line in ax.lines[before:]]]))]
    builtin(name, f"{name}(x, y, 'style')", doc)(f)


plotter("plot", "plot", "Courbe 2D")
def barres(it, args, horizontal=False):
    """bar et barh comme Matlab : vecteur, ou matrice en barres groupées (ou 'stacked'), largeur et couleur facultatives."""
    nom = "barh" if horizontal else "bar"
    donnees, empile, couleur, options, i = [], False, None, {}, 0
    while i < len(args):
        v = args[i]
        if isinstance(v, Char):
            mot = v.text().lower()
            if mot in ("stacked", "grouped"):
                empile = mot == "stacked"
            elif mot in ("facecolor", "edgecolor", "linewidth", "barwidth") and i + 1 < len(args):
                val = args[i + 1]
                val = val.text() if isinstance(val, Char) else numeric(val).ravel().tolist()
                options[mot] = val[0] if isinstance(val, list) and len(val) == 1 else val
                i += 1
            elif mot and mot[0] in "rgbcmykw":
                couleur = mot[0]
            else:
                raise MError(f"{nom} : option « {v.text()} » non reconnue.")
        else:
            donnees.append(numeric(v))
        i += 1
    if not donnees:
        raise MError(f"{nom} attend des données à tracer.")
    largeur = float(options.pop("barwidth", 0.8))
    if len(donnees) == 3 or (len(donnees) == 2 and donnees[1].size == 1 and donnees[0].size != 1):
        largeur = float(donnees.pop().flat[0])
    y = np.asarray(donnees[-1], dtype=float)
    y = y.reshape(-1, 1) if y.ndim < 2 or 1 in y.shape else y
    x = np.asarray(donnees[0], dtype=float).ravel() if len(donnees) == 2 else np.arange(1, y.shape[0] + 1, dtype=float)
    if len(x) != y.shape[0]:
        if y.shape[1] == len(x):
            y = y.T
        else:
            raise MError(f"{nom} : x et y doivent avoir la même longueur ({len(x)} et {y.shape[0]}).")
    if y.size > 20000:
        raise MError(f"{nom} : trop de barres (20 000 au maximum).")
    couleur = options.pop("facecolor", couleur)
    if couleur is not None:
        options["color"] = couleur
    ax = it.figures.axes(fresh=True)
    groupes = y.shape[1]
    ecart = float(np.min(np.diff(np.unique(x)))) if len(np.unique(x)) > 1 else 1.0
    pas = largeur * ecart / (1 if empile else groupes)
    base_pos, base_neg = np.zeros(len(x)), np.zeros(len(x))
    tracer = ax.barh if horizontal else ax.bar
    for k in range(groupes):
        h = y[:, k]
        kw = dict(options)
        if empile:
            position = x
            base = np.where(h >= 0, base_pos, base_neg)
            kw["left" if horizontal else "bottom"] = base
            base_pos += np.where(h >= 0, h, 0)
            base_neg += np.where(h < 0, h, 0)
        else:
            position = x + (k - (groupes - 1) / 2) * pas
        tracer(position, h, pas, **kw)
    if len(x) <= 20:                                  # une graduation par barre, comme Matlab
        (ax.set_yticks if horizontal else ax.set_xticks)(x)


@builtin("bar", "bar(x, y)", "Diagramme en barres")
def _bar(it, args, nargout):
    barres(it, args)


plotter("scatter", "scatter", "Nuage de points")
plotter("stem", "stem", "Tracé en bâtons")
plotter("stairs", "step", "Tracé en escalier")
plotter("semilogy", "plot", "Axe y logarithmique", ("y",))
plotter("semilogx", "plot", "Axe x logarithmique", ("x",))
plotter("loglog", "plot", "Axes logarithmiques", ("x", "y"))


@builtin("hist", "hist(x, n)", "Histogramme")
@builtin("histogram", "histogram(x, n)", "Histogramme")
def _hist(it, a, n):
    it.figures.axes(fresh=True).hist(numeric(a[0]).flatten(), integer(a[1]) if len(a) > 1 else 10,
                                     edgecolor="white")


@builtin("figure", "figure // figure(n) // figure('Name', 'titre')")
def _figure(it, a, n):
    number = None
    if a and not isinstance(a[0], Char):
        number, a = integer(a[0]), a[1:]
    elif a and re.fullmatch(r"\d+", a[0].text().strip()):
        number, a = int(a[0].text()), a[1:]
    fig = it.figures.figure(number)
    for k in range(0, len(a) - 1, 2):
        if text_of(a[k]).lower() == "name":
            fig.set_label(text_of(a[k + 1]))
    return [num(float(it.figures.current))] if n else None


@builtin("close", "close all", "Ferme les figures")
def _close(it, a, n):
    if a and isinstance(a[0], Char):
        t = a[0].text()
        it.figures.close("all" if t == "all" else int(t))
    else:
        it.figures.close(integer(a[0]) if a else None)


@builtin("hold", "hold on | off", "Superpose les tracés")
def _hold(it, a, n):
    it.figures.axes()
    cur = it.figures.current
    on = text_of(a[0]) == "on" if a else cur not in it.figures.holding
    (it.figures.holding.add if on else it.figures.holding.discard)(cur)


@builtin("grid", "grid on | off", "Grille")
def _grid(it, a, n):
    it.figures.axes().grid(not a or text_of(a[0]) == "on")


@builtin("axis", "axis([x1 x2 y1 y2])", "Limites des axes")
def _axis(it, a, n):
    ax = it.figures.axes()
    if isinstance(a[0], Char):
        t = a[0].text()
        ax.axis({"tight": "tight", "equal": "equal", "off": "off", "on": "on", "square": "square"}[t])
    else:
        v = [float(x) for x in numeric(a[0]).flat]
        if len(v) not in (4, 6) or (len(v) == 6 and not hasattr(ax, "set_zlim")):
            raise MError("axis attend [xmin xmax ymin ymax] (ou 6 valeurs avec zmin zmax pour un graphique 3D).")
        if hasattr(ax, "set_zlim"):                       # graphique 3D : matplotlib n'accepte pas axis([4 valeurs])
            ax.set_xlim(v[0], v[1]); ax.set_ylim(v[2], v[3])
            if len(v) == 6:
                ax.set_zlim(v[4], v[5])
        else:
            ax.axis(v)


def label(name, method, doc):
    builtin(name, f"{name}('texte')", doc)(
        lambda it, a, n: getattr(it.figures.axes(), method)(text_of(a[0])) and None)


label("title", "set_title", "Titre")
label("xlabel", "set_xlabel", "Nom de l'axe x")
label("ylabel", "set_ylabel", "Nom de l'axe y")


@builtin("xlim", "xlim([a b])", "Limites en x")
def _xlim(it, a, n):
    it.figures.axes().set_xlim(*numeric(a[0]).flat)


@builtin("ylim", "ylim([a b])", "Limites en y")
def _ylim(it, a, n):
    it.figures.axes().set_ylim(*numeric(a[0]).flat)


@builtin("legend", "legend('a', 'b')", "Légende")
def _legend(it, a, n):
    it.figures.axes().legend([text_of(v) for v in a])


@builtin("subplot", "subplot(m, n, p)", "Plusieurs tracés par figure")
def _subplot(it, a, n):
    fig = it.figures.figs[it.figures.current] if it.figures.current in it.figures.figs else it.figures.figure(1)
    m, k, p = (integer(v) for v in a)
    for ax in fig.axes:
        if ax.get_subplotspec().get_geometry()[:3] == (m, k, p - 1):
            fig.sca(ax)
            break
    else:
        fig.sca(fig.add_subplot(m, k, p))
    it.figures.dirty.add(it.figures.current)
