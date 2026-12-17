"""Fonctions MATLAB complémentaires (1.2.6). Elles n'utilisent que des modules déjà livrés
avec les installateurs, pour arriver par la simple mise à jour."""
import datetime
import itertools
import math
import os
import re

import numpy as np

from .analyse import MError, KEYWORDS
from .protection import check_write
from .valeurs import (Char, Cell, Struct, StructArray, Func, num, numeric, size_of, class_of, scalar,
                      integer, text_of, cast_int, display, is_int)
from .fonctions import BUILTINS, builtin, elementwise, two, binary, unary, limit


def column(values):
    return np.asarray(values, dtype=float).reshape((-1, 1))


def row(values):
    return np.asarray(values).reshape((1, -1))


def bool_(x):
    return np.array([[bool(x)]])


def cell_of(items, shape=None):
    a = np.empty(len(items), dtype=object)
    for k, v in enumerate(items):
        a[k] = v
    return Cell(a.reshape(shape or (1, len(items))))


def vector(v):
    return numeric(v).flatten(order="F")


def along(a, rest):
    """Dimension de travail : donnée en argument, sinon la première non unitaire."""
    return integer(rest[0]) - 1 if rest else (1 if a.shape[0] == 1 else 0)


def like(source, values):
    """Résultat orienté comme le vecteur d'origine."""
    values = np.asarray(values)
    return num(values.reshape((-1, 1) if numeric(source).shape[1] == 1 and numeric(source).shape[0] > 1 else (1, -1)))


# ------------------------------------------------------------------ trigonométrie et fonctions spéciales
_gamma = np.vectorize(lambda x: math.gamma(x) if x > 0 or x != round(x) else math.inf, otypes=[float])
_erf = np.vectorize(math.erf, otypes=[float])
for _n, _f in [("sec", lambda a: 1 / np.cos(a)), ("csc", lambda a: 1 / np.sin(a)), ("cot", lambda a: 1 / np.tan(a)),
               ("asinh", np.arcsinh), ("sind", lambda a: np.where(np.mod(a, 180) == 0, 0.0, np.sin(np.radians(a)))),
               ("cosd", lambda a: np.where(np.mod(a - 90, 180) == 0, 0.0, np.cos(np.radians(a)))),
               ("tand", lambda a: np.tan(np.radians(a))), ("atand", lambda a: np.degrees(np.arctan(a))),
               ("deg2rad", np.radians), ("rad2deg", np.degrees), ("expm1", np.expm1), ("log1p", np.log1p),
               ("gamma", _gamma), ("erf", _erf)]:
    elementwise(_n, _f, "")
elementwise("acosh", np.arccosh, "", lambda a: a < 1)
elementwise("atanh", np.arctanh, "", lambda a: np.abs(a) > 1)
elementwise("asind", lambda a: np.degrees(np.arcsin(a)), "")
elementwise("acosd", lambda a: np.degrees(np.arccos(a)), "")


def _nthroot(a, n):
    if np.any((a < 0) & (np.mod(n, 2) != 1)):
        raise MError("nthroot : un nombre négatif demande une racine impaire.")
    return np.sign(a) * np.abs(a) ** (1.0 / n)


two("nthroot", _nthroot, "")


# ------------------------------------------------------------------ types et constantes
INTS = ("int8", "int16", "int32", "int64", "uint8", "uint16", "uint32", "uint64")
for _t in INTS:
    builtin(_t, f"{_t}(x)")(lambda it, a, n, t=_t: cast_int(numeric(a[0]), np.dtype(t)))
builtin("single", "single(x)")(lambda it, a, n: num(numeric(a[0]).astype(np.float32).astype(float)))
builtin("intmax", "intmax('int32')")(lambda it, a, n: np.array([[np.iinfo(text_of(a[0]) if a else "int32").max]],
                                                             dtype=text_of(a[0]) if a else "int32"))
builtin("intmin", "intmin('int32')")(lambda it, a, n: np.array([[np.iinfo(text_of(a[0]) if a else "int32").min]],
                                                             dtype=text_of(a[0]) if a else "int32"))
builtin("realmax", "realmax")(lambda it, a, n: num(np.finfo(float).max))
builtin("realmin", "realmin")(lambda it, a, n: num(np.finfo(float).tiny))
builtin("flintmax", "flintmax")(lambda it, a, n: num(2.0 ** 53))


@builtin("idivide", "idivide(a, b)")
def _idivide(it, a, n):
    x, y = a[0], a[1]
    dtype = numeric(x).dtype if is_int(x) else numeric(y).dtype
    if not (is_int(x) or is_int(y)):
        raise MError("idivide : au moins un argument doit être un entier (int32, uint8…).")
    way = text_of(a[2]) if len(a) > 2 else "fix"
    round_ = {"fix": np.trunc, "floor": np.floor, "ceil": np.ceil, "round": np.round}.get(way, np.trunc)
    return cast_int(round_(numeric(x).astype(float) / numeric(y).astype(float)), dtype)


@builtin("isa", "isa(x, 'classe')")
def _isa(it, a, n):
    kind, wanted = class_of(a[0]), text_of(a[1])
    groups = {"numeric": INTS + ("double", "single"), "float": ("double", "single"), "integer": INTS}
    return bool_(kind == wanted or kind in groups.get(wanted, ()))


builtin("isinteger", "isinteger(x)")(lambda it, a, n: bool_(class_of(a[0]) in INTS))
builtin("isfloat", "isfloat(x)")(lambda it, a, n: bool_(class_of(a[0]) in ("double", "single")))
builtin("iscellstr", "iscellstr(c)")(lambda it, a, n: bool_(type(a[0]) is Cell and all(isinstance(v, Char) for v in a[0].a.flat)))
builtin("isobject", "isobject(x)")(lambda it, a, n: bool_(False))


# ------------------------------------------------------------------ tableaux
def _rows_order(a, keys):
    order = np.arange(a.shape[0])
    for k in reversed(keys):
        values = a[order, abs(k) - 1].real
        order = order[np.argsort(-values if k < 0 else values, kind="stable")]
    return order


@builtin("sortrows", "sortrows(A, colonne)")
def _sortrows(it, a, n):
    m = numeric(a[0])
    keys = list(range(1, m.shape[1] + 1))
    if len(a) > 1:
        if isinstance(a[1], Char):
            keys = [-k for k in keys] if a[1].text() == "descend" else keys
        else:
            keys = [int(k) for k in vector(a[1]).real]
    order = _rows_order(m, keys)
    out = m[order]
    return (Char(out) if isinstance(a[0], Char) else out), column(order + 1)


@builtin("circshift", "circshift(A, k)")
def _circshift(it, a, n):
    m = numeric(a[0])
    k = integer(a[1])
    d = along(m, a[2:])
    out = np.roll(m, k, axis=d)
    return Char(out) if isinstance(a[0], Char) else out


builtin("horzcat", "horzcat(a, b)")(lambda it, a, n: _join(a, 1))
builtin("vertcat", "vertcat(a, b)")(lambda it, a, n: _join(a, 0))
builtin("cat", "cat(dim, a, b)")(lambda it, a, n: _join(a[1:], integer(a[0]) - 1))


def _join(items, axis):
    from .fonctions import join
    if axis not in (0, 1):
        raise MError("Seules les matrices à 1 ou 2 dimensions sont prises en charge.")
    return join(list(items), axis)


builtin("flip", "flip(x)")(lambda it, a, n: np.flip(numeric(a[0]), axis=along(numeric(a[0]), a[1:])))
builtin("rot90", "rot90(A, k)")(lambda it, a, n: np.rot90(numeric(a[0]), integer(a[1]) if len(a) > 1 else 1))
builtin("ismatrix", "ismatrix(x)")(lambda it, a, n: bool_(True))
builtin("isdiag", "isdiag(A)")(lambda it, a, n: bool_(np.all(numeric(a[0]) == np.diag(np.diag(numeric(a[0])))) if numeric(a[0]).shape[0] == numeric(a[0]).shape[1] else np.count_nonzero(numeric(a[0]) - np.eye(*numeric(a[0]).shape) * numeric(a[0])) == 0))
builtin("issymmetric", "issymmetric(A)")(lambda it, a, n: bool_(np.array_equal(numeric(a[0]), numeric(a[0]).T)))
builtin("istriu", "istriu(A)")(lambda it, a, n: bool_(np.count_nonzero(np.tril(numeric(a[0]), -1)) == 0))
builtin("istril", "istril(A)")(lambda it, a, n: bool_(np.count_nonzero(np.triu(numeric(a[0]), 1)) == 0))
builtin("issorted", "issorted(x)")(lambda it, a, n: bool_(np.all(np.diff(vector(a[0]).real) >= 0)))


@builtin("sub2ind", "sub2ind(taille, ligne, colonne)")
def _sub2ind(it, a, n):
    size = [int(v) for v in vector(a[0]).real]
    r, c = numeric(a[1]).real, numeric(a[2]).real
    if np.any(r < 1) or np.any(r > size[0]) or np.any(c < 1) or np.any(c > size[1]):
        raise MError("sub2ind : indice hors de la matrice.")
    return num((c - 1) * size[0] + r)


@builtin("ind2sub", "[r, c] = ind2sub(taille, i)")
def _ind2sub(it, a, n):
    size = [int(v) for v in vector(a[0]).real]
    i = numeric(a[1]).real - 1
    if n < 2:
        return num(i + 1)
    return num(np.mod(i, size[0]) + 1), num(np.floor(i / size[0]) + 1)


def running(name, pick):
    @builtin(name, f"{name}(x)")
    def f(it, a, n):
        m = numeric(a[0])
        return num(pick.accumulate(m, axis=along(m, a[1:])))


running("cummax", np.maximum)
running("cummin", np.minimum)


def statistic(name, func):
    @builtin(name, f"{name}(x)")
    def f(it, a, n):
        m = numeric(a[0])
        if m.size == 0:
            return num(np.nan)
        d = along(m, a[1:])
        return num(np.expand_dims(func(m, d), d))


statistic("rms", lambda m, d: np.sqrt(np.mean(np.abs(m) ** 2, axis=d)))
statistic("vecnorm", lambda m, d: np.sqrt(np.sum(np.abs(m) ** 2, axis=d)))
statistic("geomean", lambda m, d: np.exp(np.mean(np.log(m), axis=d)))
statistic("harmmean", lambda m, d: 1.0 / np.mean(1.0 / m, axis=d))


@builtin("prctile", "prctile(x, p)")
def _prctile(it, a, n):
    x, p = vector(a[0]).real, vector(a[1]).real
    x = np.sort(x[~np.isnan(x)])
    positions = (np.arange(x.size) + 0.5) * 100.0 / x.size
    return like(a[1], np.interp(p, positions, x))


builtin("quantile", "quantile(x, p)")(lambda it, a, n: _prctile(it, [a[0], num(numeric(a[1]) * 100)], n))


@builtin("histc", "histc(x, bords)")
def _histc(it, a, n):
    x, edges = vector(a[0]).real, vector(a[1]).real
    counts = [np.sum((x >= edges[k]) & (x < edges[k + 1])) for k in range(edges.size - 1)] + [np.sum(x == edges[-1])]
    return like(a[1], np.array(counts, float))


@builtin("histcounts", "[n, bords] = histcounts(x, k)")
def _histcounts(it, a, n):
    x = vector(a[0]).real
    bins = integer(a[1]) if len(a) > 1 and numeric(a[1]).size == 1 else (vector(a[1]).real if len(a) > 1 else "auto")
    counts, edges = np.histogram(x[~np.isnan(x)], bins=bins)
    return row(counts.astype(float)), row(edges)


@builtin("accumarray", "accumarray(indices, valeurs)")
def _accumarray(it, a, n):
    index = vector(a[0]).real.astype(int)
    if np.any(index < 1):
        raise MError("accumarray : les indices commencent à 1.")
    values = vector(a[1]) if numeric(a[1]).size > 1 else np.full(index.size, vector(a[1])[0])
    limit(int(index.max()), 1)
    out = np.zeros((int(index.max()), 1))
    np.add.at(out[:, 0], index - 1, values.real)
    return out


@builtin("bsxfun", "bsxfun(@f, a, b)")
def _bsxfun(it, a, n):
    return it.call(a[0], [np.asarray(x) for x in np.broadcast_arrays(numeric(a[1]), numeric(a[2]))], 1)[0]


@builtin("isequaln", "isequaln(a, b)")
def _isequaln(it, a, n):
    x, y = numeric(a[0]), numeric(a[1])
    return bool_(x.shape == y.shape and np.array_equal(x, y, equal_nan=True))


@builtin("setxor", "setxor(a, b)")
def _setxor(it, a, n):
    out = np.setxor1d(vector(a[0]), vector(a[1]))
    return out.reshape((1, -1))


@builtin("perms", "perms(v)")
def _perms(it, a, n):
    v = list(vector(a[0]))
    if len(v) > 8:
        raise MError("perms : au plus 8 éléments.")
    out = np.array(list(itertools.permutations(v[::-1])))
    return Char(out) if isinstance(a[0], Char) else num(out)


@builtin("factor", "factor(n)")
def _factor(it, a, n):
    x = integer(a[0])
    if x < 0 or x > 10 ** 12:
        raise MError("factor : nombre entier entre 0 et 10^12.")
    if x < 4:
        return num(x)
    out, d = [], 2
    while d * d <= x:
        while x % d == 0:
            out.append(d)
            x //= d
        d += 1
    return num(out + ([x] if x > 1 else []))


@builtin("deal", "[a, b] = deal(x, y)")
def _deal(it, a, n):
    if len(a) == 1:
        return tuple(a[0] for _ in range(max(n, 1)))
    if len(a) != max(n, 1):
        raise MError("deal : autant d'entrées que de sorties.")
    return tuple(a)


# ------------------------------------------------------------------ algèbre linéaire
def square(v, name):
    m = numeric(v)
    if m.shape[0] != m.shape[1]:
        raise MError(f"« {name} » demande une matrice carrée.")
    return m.astype(complex if np.iscomplexobj(m) else float)


builtin("pinv", "pinv(A)")(lambda it, a, n: num(np.linalg.pinv(numeric(a[0]).astype(float))))
builtin("cond", "cond(A)")(lambda it, a, n: num(np.linalg.cond(numeric(a[0]).astype(float))))


@builtin("rref", "rref(A)")
def _rref(it, a, n):
    m = numeric(a[0]).astype(float).copy()
    rows, cols = m.shape
    tol = max(rows, cols) * np.finfo(float).eps * (np.abs(m).sum(axis=1).max() if m.size else 0)
    r = 0
    for c in range(cols):
        if r >= rows:
            break
        p = r + int(np.argmax(np.abs(m[r:, c])))
        if abs(m[p, c]) <= tol:
            m[r:, c] = 0
            continue
        m[[r, p]] = m[[p, r]]
        m[r] /= m[r, c]
        for i in range(rows):
            if i != r:
                m[i] -= m[i, c] * m[r]
        r += 1
    return m


def _basis(m, kernel):
    u, s, vt = np.linalg.svd(m)
    rank = int(np.sum(s > max(m.shape) * np.finfo(float).eps * (s.max() if s.size else 0)))
    return vt[rank:].T.conj() if kernel else u[:, :rank]


builtin("null", "null(A)")(lambda it, a, n: num(_basis(numeric(a[0]).astype(float), True)))
builtin("orth", "orth(A)")(lambda it, a, n: num(_basis(numeric(a[0]).astype(float), False)))


@builtin("lu", "[L, U, P] = lu(A)")
def _lu(it, a, n):
    from scipy.linalg import lu
    p, l, u = lu(square(a[0], "lu"))
    if n >= 3:
        return l, u, p.T
    return (p @ l, u) if n == 2 else np.tril(p.T @ p @ l, -1) + u


@builtin("qr", "[Q, R] = qr(A)")
def _qr(it, a, n):
    q, r = np.linalg.qr(numeric(a[0]).astype(float), mode="complete")
    return (q, r) if n >= 2 else r


@builtin("chol", "R = chol(A)")
def _chol(it, a, n):
    try:
        return np.linalg.cholesky(square(a[0], "chol")).T.conj()
    except np.linalg.LinAlgError:
        raise MError("chol : la matrice n'est pas définie positive.")


@builtin("expm", "expm(A)")
def _expm(it, a, n):
    from scipy.linalg import expm
    return num(expm(square(a[0], "expm")))


# ------------------------------------------------------------------ polynômes, intégration, optimisation, EDO
builtin("polyder", "polyder(p)")(lambda it, a, n: row(np.atleast_1d(np.polyder(vector(a[0])))))


@builtin("polyint", "polyint(p, k)")
def _polyint(it, a, n):
    return row(np.polyint(vector(a[0]), 1, [scalar(a[1]) if len(a) > 1 else 0]))


@builtin("deconv", "[q, r] = deconv(u, v)")
def _deconv(it, a, n):
    u, v = vector(a[0]).astype(float), vector(a[1]).astype(float)
    if v.size == 0 or v[0] == 0:
        raise MError("deconv : le premier coefficient du diviseur ne doit pas être nul.")
    if u.size < v.size:
        return num(0), row(u)
    q = np.zeros(u.size - v.size + 1)
    r = u.copy()
    for k in range(q.size):
        q[k] = r[k] / v[0]
        r[k:k + v.size] -= q[k] * v
    return row(q), row(r)


@builtin("filter", "y = filter(b, a, x)")
def _filter(it, a, n):
    b, den, x = vector(a[0]).astype(float), vector(a[1]).astype(float), vector(a[2]).astype(float)
    if den.size == 0 or den[0] == 0:
        raise MError("filter : le premier coefficient de a ne doit pas être nul.")
    b, den = b / den[0], den / den[0]
    y = np.zeros(x.size)
    for k in range(x.size):
        y[k] = sum(b[i] * x[k - i] for i in range(min(b.size, k + 1))) \
            - sum(den[i] * y[k - i] for i in range(1, min(den.size, k + 1)))
    return like(a[2], y)


@builtin("cumtrapz", "cumtrapz(x, y)")
def _cumtrapz(it, a, n):
    y = vector(a[-1])
    x = vector(a[0]) if len(a) > 1 else np.arange(1, y.size + 1)
    if x.size != y.size:
        raise MError("cumtrapz : x et y doivent avoir la même taille.")
    return like(a[-1], np.concatenate([[0], np.cumsum(np.diff(x) * (y[1:] + y[:-1]) / 2)])[:y.size])


def evaluator(it, func):
    def f(*values):
        if it.stop:
            raise KeyboardInterrupt
        out = it.call(func, [num(v) for v in values], 1)
        if not out:
            raise MError("La fonction doit retourner une valeur.")
        return numeric(out[0])
    return f


@builtin("fminbnd", "[x, fx] = fminbnd(f, a, b)")
def _fminbnd(it, a, n):
    from scipy.optimize import minimize_scalar
    f = evaluator(it, a[0])
    r = minimize_scalar(lambda x: float(f(x).flat[0].real), bounds=(scalar(a[1]), scalar(a[2])), method="bounded",
                        options={"xatol": 1e-8})
    return num(r.x), num(r.fun)


@builtin("fminsearch", "[x, fx] = fminsearch(f, x0)")
def _fminsearch(it, a, n):
    from scipy.optimize import minimize
    f = evaluator(it, a[0])
    start = numeric(a[1]).astype(float)
    r = minimize(lambda v: float(f(v.reshape(start.shape)).flat[0].real), start.flatten(), method="Nelder-Mead",
                 options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 400 * start.size, "maxfev": 400 * start.size})
    return num(r.x.reshape(start.shape)), num(r.fun)


def solver(name, method):
    @builtin(name, f"[t, y] = {name}(f, [t0 tf], y0)")
    def f(it, a, n):
        from scipy.integrate import solve_ivp
        call = evaluator(it, a[0])
        times, y0 = vector(a[1]).astype(float), vector(a[2]).astype(float)
        if times.size < 2:
            raise MError(f"{name} : donnez l'intervalle de temps [t0 tf].")

        def derivative(t, y):
            d = call(t, y.reshape((-1, 1))).flatten(order="F")
            if d.size != y.size:
                raise MError(f"{name} : la fonction doit retourner {y.size} dérivée(s).")
            return d.astype(float)

        wanted = times if times.size > 2 else None
        tol = {"reltol": 1e-6, "abstol": 1e-9}
        if len(a) > 3 and isinstance(a[3], Struct):               # odeset('RelTol', …, 'AbsTol', …)
            for key, value in a[3].f.items():
                if key.lower() in tol:
                    try:
                        tol[key.lower()] = max(float(scalar(value)), 1e-14)
                    except Exception:
                        pass
        r = solve_ivp(derivative, (times[0], times[-1]), y0, method=method, t_eval=wanted,
                      rtol=tol["reltol"], atol=tol["abstol"], dense_output=wanted is None)
        if not r.success:
            raise MError(f"{name} : résolution impossible ({r.message}).")
        t, y = r.t, r.y
        if wanted is None:                       # points intermédiaires, comme ode45 de MATLAB
            t = np.unique(np.concatenate([np.linspace(r.t[k], r.t[k + 1], 5) for k in range(r.t.size - 1)]))
            t = t[::-1] if times[-1] < times[0] else t
            y = r.sol(t)
        if n < 2:
            raise MError(f"{name} : écrivez [t, y] = {name}(...).")
        return column(t), y.T.copy()


solver("ode45", "RK45")
solver("ode23", "RK23")


@builtin("integral2", "integral2(f, xa, xb, ya, yb)")
def _integral2(it, a, n):
    from scipy.integrate import dblquad
    f = evaluator(it, a[0])
    value, _ = dblquad(lambda y, x: float(f(x, y).flat[0].real), scalar(a[1]), scalar(a[2]), scalar(a[3]), scalar(a[4]))
    return num(value)


# ------------------------------------------------------------------ textes et conversions
@builtin("func2str", "func2str(f)")
def _func2str(it, a, n):
    from .interpreteur import describe_function
    return Char.of(describe_function(a[0]))


@builtin("str2func", "str2func('sin')")
def _str2func(it, a, n):
    text = text_of(a[0]).strip()
    if not text.startswith("@"):
        return Func(name=text)
    it.run("minilab_tmp__ = " + text + ";")
    return it.scope.vars.pop("minilab_tmp__")


def whole(v, name):
    x = integer(v)
    if x < 0:
        raise MError(f"« {name} » demande un entier positif ou nul.")
    return x


def to_base(name, base_of):
    @builtin(name, f"{name}(n)")
    def f(it, a, n):
        base, rest = base_of(a)
        digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        out = []
        for value in vector(a[0]):
            x, s = whole(num(value), name), ""
            while True:
                x, r = divmod(x, base)
                s = digits[r] + s
                if not x:
                    break
            out.append(s)
        width = max([len(s) for s in out] + ([integer(rest[0])] if rest else []))
        return Char([[ord(c) for c in s.rjust(width, "0")] for s in out])


to_base("dec2bin", lambda a: (2, a[1:]))
to_base("dec2hex", lambda a: (16, a[1:]))
to_base("dec2base", lambda a: (integer(a[1]), a[2:]))


def from_base(name, base_of):
    @builtin(name, f"{name}(texte)")
    def f(it, a, n):
        texts = [v.text() for v in a[0].a.flat] if isinstance(a[0], Cell) else \
            (a[0].lines() if isinstance(a[0], Char) else [text_of(a[0])])
        try:
            return column([int(t.replace(" ", ""), base_of(a)) for t in texts])
        except ValueError:
            raise MError(f"« {name} » : texte non reconnu dans cette base.")


from_base("bin2dec", lambda a: 2)
from_base("hex2dec", lambda a: 16)
from_base("base2dec", lambda a: integer(a[1]))


def characters(name, test):
    @builtin(name, f"{name}(texte)")
    def f(it, a, n):
        v = a[0]
        if not isinstance(v, Char):
            return np.zeros(size_of(v), dtype=bool)
        return np.vectorize(lambda c: test(chr(int(c))), otypes=[bool])(v.a) if v.a.size else np.zeros(v.a.shape, bool)


characters("isspace", str.isspace)
characters("isletter", str.isalpha)
characters("isdigit", str.isdigit)


@builtin("isstrprop", "isstrprop(texte, 'type')")
def _isstrprop(it, a, n):
    tests = {"alpha": str.isalpha, "digit": str.isdigit, "alphanum": str.isalnum, "wspace": str.isspace,
             "upper": str.isupper, "lower": str.islower, "punct": lambda c: c.isprintable() and not c.isalnum() and not c.isspace()}
    kind = text_of(a[1])
    if kind not in tests:
        raise MError(f"isstrprop : type inconnu « {kind} ».")
    text = text_of(a[0])
    return np.array([[tests[kind](c) for c in text]], dtype=bool).reshape((1, len(text)))


def each_text(v, f):
    """Applique f à un texte, ou à chaque texte d'une cellule."""
    if isinstance(v, Cell):
        out = np.empty(v.a.shape, dtype=object)
        for i in np.ndindex(v.a.shape):
            out[i] = f(text_of(v.a[i]))
        return Cell(out)
    return f(text_of(v))


def text_function(name, usage, f):
    builtin(name, usage)(lambda it, a, n: each_text(a[0], lambda s: f(s, a[1:])))


text_function("deblank", "deblank(s)", lambda s, r: Char.of(s.rstrip()))
text_function("reverse", "reverse(s)", lambda s, r: Char.of(s[::-1]))
text_function("erase", "erase(s, motif)", lambda s, r: Char.of(s.replace(text_of(r[0]), "")))
text_function("count", "count(s, motif)", lambda s, r: num(s.count(text_of(r[0])) if text_of(r[0]) else 0))
text_function("extractBefore", "extractBefore(s, motif)", lambda s, r: Char.of(s.split(text_of(r[0]), 1)[0]))
text_function("extractAfter", "extractAfter(s, motif)", lambda s, r: Char.of((s.split(text_of(r[0]), 1) + [""])[1]))


def prefix(name, fold):
    @builtin(name, f"{name}(a, b, n)")
    def f(it, a, n):
        k = integer(a[2])
        x, y = a[0], a[1]
        if not isinstance(x, Char) or not isinstance(y, Char):
            return bool_(False)
        s, t = x.text(), y.text()
        return bool_(len(s) >= k and len(t) >= k and fold(s[:k]) == fold(t[:k]))


prefix("strncmp", str)
prefix("strncmpi", str.lower)


@builtin("char", "char(codes) ou char('a', 'bb')")
def _char(it, a, n):
    if len(a) == 1 and isinstance(a[0], np.ndarray):
        return Char(a[0].astype(float))
    lines = []
    for v in a:
        if isinstance(v, Cell):
            lines += [text_of(x) for x in v.a.flatten(order="F")]
        elif isinstance(v, Char):
            lines += v.lines() or [""]
        else:
            lines.append("".join(chr(int(c)) for c in vector(v)))
    width = max((len(s) for s in lines), default=0)
    if not width:
        return Char.of("")
    return Char([[ord(c) for c in s.ljust(width)] for s in lines])


builtin("string", "string(x)")(lambda it, a, n: a[0] if isinstance(a[0], (Char, Cell)) else
                               it.call_name("num2str", [a[0]], 1)[0])


@builtin("cellstr", "cellstr(s)")
def _cellstr(it, a, n):
    if isinstance(a[0], Cell):
        return a[0]
    lines = a[0].lines() if a[0].a.size else [""]
    return cell_of([Char.of(s.rstrip()) for s in lines], (len(lines), 1))


def translate_pattern(pattern):
    return re.sub(r"\(\?<([A-Za-z]\w*)>", r"(?P<\1>", pattern)


@builtin("regexp", "regexp(s, motif, 'match')")
def _regexp(it, a, n, flags=0):
    text, pattern = text_of(a[0]), translate_pattern(text_of(a[1]))
    options = [text_of(v) for v in a[2:]]
    once = "once" in options
    options = [o for o in options if o != "once"]
    if "ignorecase" in options:
        flags, options = flags | re.IGNORECASE, [o for o in options if o != "ignorecase"]
    try:
        found = list(re.finditer(pattern, text, flags))
    except re.error as e:
        raise MError(f"Expression régulière invalide : {e}")
    if once:
        found = found[:1]

    def pick(option):
        if option in ("start", "end"):
            values = [m.start() + 1 if option == "start" else m.end() for m in found]
            return num(values[0]) if once and values else num(values) if values else np.zeros((1, 0))
        if option == "match":
            values = [Char.of(m.group(0)) for m in found]
        elif option == "tokens":
            values = [cell_of([Char.of(g or "") for g in (m.groups() or (m.group(0),))]) for m in found]
        elif option == "split":
            marks = [0] + [x for m in found for x in (m.start(), m.end())] + [len(text)]
            return cell_of([Char.of(text[marks[k]:marks[k + 1]]) for k in range(0, len(marks), 2)])
        elif option == "names":
            return Struct({k: Char.of(v or "") for k, v in (found[0].groupdict() if found else {}).items()})
        else:
            raise MError(f"regexp : option inconnue « {option} ».")
        if once:
            return values[0] if values else Char.of("")
        return cell_of(values)

    order = options or ["start", "end", "tokenExtents", "match", "tokens", "names", "split"]
    order = [o for o in order if o != "tokenExtents"]
    return tuple(pick(o) for o in order[:max(n, 1)])


builtin("regexpi", "regexpi(s, motif)")(lambda it, a, n: _regexp(it, a, n, re.IGNORECASE))


@builtin("regexprep", "regexprep(s, motif, remplacement)")
def _regexprep(it, a, n):
    new = re.sub(r"\$(\d)", r"\\g<\1>", text_of(a[2]))
    try:
        return each_text(a[0], lambda s: Char.of(re.sub(translate_pattern(text_of(a[1])), new, s)))
    except re.error as e:
        raise MError(f"Expression régulière invalide : {e}")


# ------------------------------------------------------------------ structures
def need_struct(v, name):
    if not isinstance(v, (Struct, StructArray)):
        raise MError(f"« {name} » attend une structure.")
    return v


@builtin("rmfield", "s = rmfield(s, 'champ')")
def _rmfield(it, a, n):
    s = need_struct(a[0], "rmfield")
    name = text_of(a[1])
    items = [s] if isinstance(s, Struct) else list(s.a.flat)
    if any(name not in x.f for x in items):
        raise MError(f"Champ « {name} » inexistant.")
    if isinstance(s, Struct):
        return Struct({k: v for k, v in s.f.items() if k != name})
    out = np.empty(s.a.shape, dtype=object)
    for i in np.ndindex(s.a.shape):
        out[i] = Struct({k: v for k, v in s.a[i].f.items() if k != name})
    return StructArray(out)


@builtin("setfield", "s = setfield(s, 'champ', v)")
def _setfield(it, a, n):
    s = need_struct(a[0], "setfield")
    return Struct({**s.f, text_of(a[1]): a[2]})


@builtin("getfield", "getfield(s, 'champ')")
def _getfield(it, a, n):
    s, name = need_struct(a[0], "getfield"), text_of(a[1])
    if name not in s.f:
        raise MError(f"Champ « {name} » inexistant.")
    return s.f[name]


builtin("numfields", "numfields(s)")(lambda it, a, n: num(len(need_struct(a[0], "numfields").f)))
builtin("orderfields", "orderfields(s)")(lambda it, a, n: Struct({k: need_struct(a[0], "orderfields").f[k] for k in sorted(a[0].f)}))
builtin("struct2cell", "struct2cell(s)")(lambda it, a, n: cell_of(list(need_struct(a[0], "struct2cell").f.values()), (len(a[0].f), 1)))


@builtin("cell2struct", "cell2struct(c, champs)")
def _cell2struct(it, a, n):
    values, names = a[0].a.flatten(order="F"), [text_of(v) for v in a[1].a.flatten(order="F")]
    if len(values) != len(names):
        raise MError("cell2struct : autant de valeurs que de noms de champs.")
    return Struct(dict(zip(names, values)))


builtin("isvarname", "isvarname('nom')")(lambda it, a, n: bool_(isinstance(a[0], Char) and bool(re.fullmatch(r"[A-Za-z]\w{0,62}", a[0].text())) and a[0].text() not in KEYWORDS))
builtin("iskeyword", "iskeyword('mot')")(lambda it, a, n: bool_(text_of(a[0]) in KEYWORDS))


# ------------------------------------------------------------------ dates, système, fichiers
def _datenum(d):
    return d.toordinal() + 366 + (d - d.replace(hour=0, minute=0, second=0, microsecond=0)).total_seconds() / 86400


builtin("now", "now")(lambda it, a, n: num(_datenum(datetime.datetime.now())))
builtin("date", "date")(lambda it, a, n: Char.of(datetime.datetime.now().strftime("%d-%m-%Y")))


@builtin("clock", "clock")
def _clock(it, a, n):
    d = datetime.datetime.now()
    return row([d.year, d.month, d.day, d.hour, d.minute, d.second + d.microsecond / 1e6]).astype(float)


@builtin("weekday", "weekday(datenum)")
def _weekday(it, a, n):
    return num(datetime.date.fromordinal(int(scalar(a[0])) - 366).isoweekday() % 7 + 1)


builtin("version", "version")(lambda it, a, n: Char.of("MiniLab"))
builtin("computer", "computer")(lambda it, a, n: Char.of("PCWIN64" if os.name == "nt" else "GLNXA64"))
builtin("ver", "ver")(lambda it, a, n: it.write("MiniLab\n"))
builtin("more", "more off")(lambda it, a, n: None)


def path_of(it, v):
    return os.path.abspath(os.path.join(it.cwd, os.path.expanduser(text_of(v).strip().strip('"'))))


builtin("isfile", "isfile('nom')")(lambda it, a, n: bool_(os.path.isfile(path_of(it, a[0]))))
builtin("isfolder", "isfolder('nom')")(lambda it, a, n: bool_(os.path.isdir(path_of(it, a[0]))))
builtin("isdir", "isdir('nom')")(lambda it, a, n: bool_(os.path.isdir(path_of(it, a[0]))))
builtin("fullfile", "fullfile(dossier, nom)")(lambda it, a, n: Char.of(os.path.join(*[text_of(v) for v in a])))


@builtin("mkdir", "mkdir nom")
def _mkdir(it, a, n):
    check_write(path_of(it, a[0]))
    try:
        os.makedirs(path_of(it, a[0]), exist_ok=True)
    except OSError as e:
        raise MError(f"Impossible de créer le dossier : {e.strerror}")


def read_numbers(it, a, name):
    path = path_of(it, a[0])
    if not os.path.isfile(path):
        raise MError(f"Fichier introuvable : {path}")
    if os.path.getsize(path) > 5_000_000:
        raise MError(f"{name} : fichier trop gros (plus de 5 Mo).")
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        lines = [line.strip() for line in f if line.strip()]
    if not lines:
        return np.zeros((0, 0))
    sep = ";" if lines[0].count(";") > lines[0].count(",") else "\t" if "\t" in lines[0] else ","
    table = []
    for line in lines:
        values = []
        for cell in line.split(sep):
            cell = cell.strip()
            try:
                values.append(float(cell.replace(",", ".") if sep == ";" else cell))
            except ValueError:
                values.append(np.nan)
        table.append(values)
    if len(table) > 1 and all(np.isnan(v) for v in table[0]):
        table = table[1:]                                  # ligne d'en-têtes
    width = max(map(len, table))
    return np.array([r + [np.nan] * (width - len(r)) for r in table])


builtin("readmatrix", "readmatrix('donnees.csv')")(lambda it, a, n: read_numbers(it, a, "readmatrix"))
builtin("csvread", "csvread('donnees.csv')")(lambda it, a, n: read_numbers(it, a, "csvread"))


def write_numbers(it, matrix, name_value):
    path = path_of(it, name_value)
    seen = getattr(it, "overwritten", set())
    if os.path.exists(path) and path not in seen:
        answer = it.read(f"Le fichier « {os.path.basename(path)} » existe déjà. Le remplacer ? (o/n) ")
        if str(answer).strip().lower() not in ("o", "oui", "y", "yes"):
            raise MError("Enregistrement annulé : le fichier existant est conservé.")
    it.overwritten = seen | {path}
    m = numeric(matrix)
    check_write(path)
    try:
        with open(path, "w", encoding="utf-8") as f:
            for r in m:
                f.write(",".join(f"{v.real:.15g}" for v in r) + "\n")
    except OSError as e:
        raise MError(f"Enregistrement impossible : {e.strerror}")


builtin("writematrix", "writematrix(A, 'donnees.csv')")(lambda it, a, n: write_numbers(it, a[0], a[1]))
builtin("csvwrite", "csvwrite('donnees.csv', A)")(lambda it, a, n: write_numbers(it, a[1], a[0]))


# ------------------------------------------------------------------ graphiques complémentaires
def axes3d(it, fresh=True):
    """Axes en 3D à la place des axes courants."""
    ax = it.figures.axes(fresh)
    if getattr(ax, "name", "") == "3d":
        return ax
    figure, spec = ax.figure, ax.get_subplotspec()
    ax.remove()
    try:
        new = figure.add_subplot(spec, projection="3d")
    except ValueError:
        raise MError("Les graphiques 3D ne sont pas disponibles sur cette installation.")
    figure.sca(new)
    return new


def surface_data(a, name):
    if len(a) >= 3 and not isinstance(a[2], Char):
        x, y, z = (numeric(v).astype(float) for v in a[:3])
        if x.shape != z.shape:
            x, y = np.meshgrid(x.flatten(), y.flatten())
    else:
        z = numeric(a[0]).astype(float)
        x, y = np.meshgrid(np.arange(1, z.shape[1] + 1), np.arange(1, z.shape[0] + 1))
    if x.shape != z.shape or min(z.shape) < 2:
        raise MError(f"{name} : donnez des matrices X, Y, Z de même taille (voir meshgrid).")
    return x, y, z


builtin("surf", "surf(X, Y, Z)")(lambda it, a, n: axes3d(it).plot_surface(*surface_data(a, "surf"), cmap="parula", edgecolor="#3a4458", linewidth=0.25) and None)
builtin("mesh", "mesh(X, Y, Z)")(lambda it, a, n: axes3d(it).plot_wireframe(*surface_data(a, "mesh"), rstride=1, cstride=1, linewidth=0.8) and None)


def contours(name, method):
    @builtin(name, f"{name}(X, Y, Z, n)")
    def f(it, a, n):
        data = surface_data(a, name)
        levels = integer(a[3]) if len(a) > 3 else integer(a[1]) if len(a) == 2 else 10
        getattr(it.figures.axes(True), method)(*data, levels)


contours("contour", "contour")
contours("contourf", "contourf")


def triples(name, method):
    @builtin(name, f"{name}(x, y, z)")
    def f(it, a, n):
        if len(a) < 3:
            raise MError(f"{name} attend x, y et z.")
        x, y, z = (vector(v).real for v in a[:3])
        if not x.size == y.size == z.size:
            raise MError(f"{name} : x, y et z doivent avoir la même longueur.")
        ax = axes3d(it)
        if method == "plot":
            from .fonctions import parse_style
            ax.plot(x, y, z, **(parse_style(text_of(a[3])) if len(a) > 3 else {}))
        else:
            ax.scatter(x, y, z)


triples("plot3", "plot")
triples("scatter3", "scatter")


@builtin("pie", "pie(valeurs, noms)")
def _pie(it, a, n):
    x = vector(a[0]).real
    if np.any(x < 0) or x.sum() <= 0:
        raise MError("pie : les valeurs doivent être positives.")
    labels = [text_of(v) for v in a[1].a.flat] if len(a) > 1 and isinstance(a[1], Cell) else None
    ax = it.figures.axes(True)
    ax.pie(x / x.sum() if x.sum() > 1 else x, labels=labels, autopct=None if labels else "%1.0f%%",
           startangle=90, normalize=x.sum() > 1)
    ax.axis("equal")


def xy(a):
    if len(a) > 1 and not isinstance(a[1], Char):
        return vector(a[0]).real, vector(a[1]).real, a[2:]
    y = vector(a[0]).real
    return np.arange(1, y.size + 1), y, a[1:]


@builtin("area", "area(x, y)")
def _area(it, a, n):
    x, y, _ = xy(a)
    it.figures.axes(True).fill_between(x, y)


@builtin("barh", "barh(x, y)")
def _barh(it, a, n):
    x, y, _ = xy(a)
    it.figures.axes(True).barh(x, y)


@builtin("fill", "fill(x, y, 'couleur')")
def _fill(it, a, n):
    x, y, rest = xy(a)
    it.figures.axes(True).fill(x, y, text_of(rest[0]) if rest else None)


@builtin("errorbar", "errorbar(x, y, erreur)")
def _errorbar(it, a, n):
    if len(a) < 3:
        raise MError("errorbar attend x, y et l'erreur.")
    it.figures.axes(True).errorbar(vector(a[0]).real, vector(a[1]).real, yerr=vector(a[2]).real, capsize=4)


@builtin("fplot", "fplot(@(x) sin(x), [a b])")
def _fplot(it, a, n):
    lo, hi = (vector(a[1]).real[:2] if len(a) > 1 else (-5.0, 5.0))
    x = np.linspace(lo, hi, 200)
    f = evaluator(it, a[0])
    y = np.array([float(f(v).flat[0].real) for v in x])
    it.figures.axes(True).plot(x, y)


def reference_line(name, method):
    @builtin(name, f"{name}(valeur)")
    def f(it, a, n):
        ax = it.figures.axes()
        for v in vector(a[0]).real:
            getattr(ax, method)(v, color="0.3", linestyle="--", linewidth=1)


reference_line("xline", "axvline")
reference_line("yline", "axhline")


@builtin("text", "text(x, y, 'texte')")
def _text(it, a, n):
    it.figures.axes().text(scalar(a[0]), scalar(a[1]), text_of(a[2]))


@builtin("zlabel", "zlabel('texte')")
def _zlabel(it, a, n):
    axes3d(it, False).set_zlabel(text_of(a[0]))


@builtin("view", "view(azimut, elevation)")
def _view(it, a, n):
    angles = (37.5 * -1, 30.0) if not a else (37.5 * -1, 30.0) if len(a) == 1 and scalar(a[0]) == 3 else \
        (0.0, 90.0) if len(a) == 1 else (scalar(a[0]), scalar(a[1]))
    axes3d(it, False).view_init(elev=angles[1], azim=angles[0] - 90)


@builtin("colorbar", "colorbar")
def _colorbar(it, a, n):
    ax = it.figures.axes()
    found = [c for c in list(ax.collections) + list(ax.images) if c.get_array() is not None]
    if not found:
        raise MError("colorbar : tracez d'abord surf, contourf ou imagesc.")
    ax.figure.colorbar(found[-1], ax=ax)


@builtin("imagesc", "imagesc(A)")
def _imagesc(it, a, n):
    it.figures.axes(True).imshow(numeric(a[0]).astype(float), aspect="auto")


def ticks(name, method):
    @builtin(name, f"{name}(valeurs)")
    def f(it, a, n):
        getattr(it.figures.axes(), method)(vector(a[0]).real)


ticks("xticks", "set_xticks")
ticks("yticks", "set_yticks")


@builtin("sgtitle", "sgtitle('texte')")
def _sgtitle(it, a, n):
    it.figures.axes().figure.suptitle(text_of(a[0]))


@builtin("clf", "clf")
def _clf(it, a, n):
    if it.figures.current in it.figures.figs:
        it.figures.figs[it.figures.current].clear()
        it.figures.dirty.add(it.figures.current)


# ------------------------------------------------------------ opérateurs sous forme de fonctions
def _operator(name, op, usage):
    @builtin(name, usage)
    def f(it, a, n):
        if len(a) != 2:
            raise MError(f"« {name} » attend deux arguments.")
        return binary(op, a[0], a[1])


for _name, _op in (("plus", "+"), ("minus", "-"), ("times", ".*"), ("rdivide", "./"), ("ldivide", ".\\"), ("mtimes", "*"),
                   ("mrdivide", "/"), ("mldivide", "\\"), ("mpower", "^"), ("eq", "=="), ("ne", "~="), ("lt", "<"),
                   ("gt", ">"), ("le", "<="), ("ge", ">="), ("and", "&"), ("or", "|")):
    _operator(_name, _op, f"c = {_name}(a, b)")


@builtin("not", "r = not(a)")
def _not(it, a, n):
    return unary("~", a[0])


@builtin("uminus", "r = uminus(a)")
def _uminus(it, a, n):
    return unary("-", a[0])


@builtin("display", "display(x)")
def _display(it, a, n):
    name = next((k for k, v in it.scope.vars.items() if v is a[0]), "ans")
    it.write(display(a[0], name, it.long, it.compact) + "\n")
