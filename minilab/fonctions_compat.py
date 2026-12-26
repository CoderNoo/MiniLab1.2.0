"""Compatibilité Matlab (1.3.4) : trigonométrie, fonctions spéciales, matrices, statistiques, texte, programmation.
N'utilise que numpy et scipy.special / scipy.linalg, présents dans tous les installateurs déjà distribués."""
import json
import os
import re
import tempfile
import uuid
import zipfile

import numpy as np
from .paresseux import linalg, special

from .analyse import MError
from .protection import check_write
from .valeurs import Char, Cell, Struct, StructArray, Func, TableObj, num, numeric, scalar, integer, text_of, truth, size_of, class_of, is_int
from .fonctions import BUILTINS, builtin, unescape, concat, dim_of
from .fonctions_plus import bool_, cell_of, path_of


def need(name, a, k):
    if len(a) < k:
        raise MError(f"{name} : il manque des arguments (voir « help {name} »).")


def real(v):
    return np.asarray(numeric(v), dtype=float)


def cval(v):
    a = numeric(v)
    return a if np.iscomplexobj(a) else np.asarray(a, dtype=float)


def mat(x):
    return num(np.asarray(x))


def vec_like(model, x):
    """Résultat en colonne si le modèle est une colonne, sinon en ligne."""
    x = np.asarray(x)
    return mat(x.reshape((-1, 1)) if model.ndim == 2 and model.shape[1] == 1 and model.shape[0] > 1 else x.reshape((1, -1)))


def elem(name, f, nargs=1):
    """Fonction appliquée élément par élément (les scalaires s'étendent)."""
    @builtin(name)
    def g(it, a, n):
        need(name, a, nargs)
        xs = [cval(v) for v in a[:nargs]]
        try:
            xs = np.broadcast_arrays(*xs)
        except ValueError:
            raise MError(f"{name} : les arguments doivent avoir la même taille.")
        with np.errstate(all="ignore"):
            return mat(f(*xs))


def plusc(f):
    """Passe en complexe hors du domaine réel, comme Matlab."""
    def g(x):
        with np.errstate(all="ignore"):
            r = f(x)
            if not np.iscomplexobj(x) and np.any(np.isnan(r) & ~np.isnan(x)):
                return f(x.astype(complex))
        return r
    return g


# ------------------------------------------------------------------ trigonométrie
RAD = np.pi / 180
for _n, _f in {
        "sec": lambda x: 1 / np.cos(x), "csc": lambda x: 1 / np.sin(x), "cot": lambda x: 1 / np.tan(x),
        "asec": plusc(lambda x: np.arccos(1 / x)), "acsc": plusc(lambda x: np.arcsin(1 / x)), "acot": lambda x: np.arctan(1 / x),
        "sech": lambda x: 1 / np.cosh(x), "csch": lambda x: 1 / np.sinh(x), "coth": lambda x: 1 / np.tanh(x),
        "asech": plusc(lambda x: np.arccosh(1 / x)), "acsch": lambda x: np.arcsinh(1 / x), "acoth": plusc(lambda x: np.arctanh(1 / x)),
        "secd": lambda x: 1 / special.cosdg(x), "cscd": lambda x: 1 / special.sindg(x), "cotd": lambda x: special.cotdg(x),
        "sinpi": lambda x: np.where(x == np.round(x), 0.0, np.sin(np.pi * x)),
        "cospi": lambda x: np.where(x - 0.5 == np.round(x - 0.5), 0.0, np.cos(np.pi * x)),
        "pow2": lambda x: 2.0 ** x,
        "wrapToPi": lambda x: np.where(np.abs(x) > np.pi, np.where((np.mod(x + np.pi, 2 * np.pi) == 0) & (x > 0), np.pi, np.mod(x + np.pi, 2 * np.pi) - np.pi), x),
        "wrapTo180": lambda x: np.where(np.abs(x) > 180, np.where((np.mod(x + 180, 360) == 0) & (x > 0), 180.0, np.mod(x + 180, 360) - 180), x),
        "wrapTo360": lambda x: np.where((np.mod(x, 360) == 0) & (x > 0), 360.0, np.mod(x, 360)),
        "wrapTo2Pi": lambda x: np.where((np.mod(x, 2 * np.pi) == 0) & (x > 0), 2 * np.pi, np.mod(x, 2 * np.pi)),
        "gammaln": special.gammaln, "erfinv": special.erfinv, "erfcinv": special.erfcinv,
        "psi": special.psi, "expint": special.exp1,
}.items():
    elem(_n, _f)

elem("atan2d", lambda y, x: np.arctan2(y, x) / RAD, 2)
elem("beta", special.beta, 2)
elem("betaln", special.betaln, 2)
elem("gammainc", lambda x, a: special.gammainc(a, x), 2)
elem("betainc", lambda x, a, b: special.betainc(a, b, x), 3)
elem("besselj", lambda nu, z: special.jv(nu, z), 2)
elem("bessely", lambda nu, z: special.yv(nu, z), 2)
elem("besseli", lambda nu, z: special.iv(nu, z), 2)
elem("besselk", lambda nu, z: special.kv(nu, z), 2)


@builtin("ellipke")
def _ellipke(it, a, n):
    need("ellipke", a, 1)
    m = real(a[0])
    return mat(special.ellipk(m)), mat(special.ellipe(m))


@builtin("cart2sph")
def _cart2sph(it, a, n):
    need("cart2sph", a, 3)
    x, y, z = np.broadcast_arrays(*(real(v) for v in a[:3]))
    return mat(np.arctan2(y, x)), mat(np.arctan2(z, np.hypot(x, y))), mat(np.sqrt(x**2 + y**2 + z**2))


@builtin("sph2cart")
def _sph2cart(it, a, n):
    need("sph2cart", a, 3)
    az, el, r = np.broadcast_arrays(*(real(v) for v in a[:3]))
    return mat(r * np.cos(el) * np.cos(az)), mat(r * np.cos(el) * np.sin(az)), mat(r * np.sin(el))


# ------------------------------------------------------------------ matrices
@builtin("columns")
def _columns(it, a, n):
    need("columns", a, 1)
    return num(float(size_of(a[0])[1]))


@builtin("blkdiag")
def _blkdiag(it, a, n):
    return mat(linalg.block_diag(*[cval(v) for v in a])) if a else mat(np.zeros((0, 0)))


@builtin("circulant")
def _circulant(it, a, n):
    need("circulant", a, 1)
    return mat(linalg.circulant(cval(a[0]).flatten()))


def size_n(name, a):
    need(name, a, 1)
    k = integer(a[0])
    if k > 3000:
        raise MError(f"{name} : matrice trop grande.")
    return max(k, 0)


@builtin("pascal")
def _pascal(it, a, n):
    k = size_n("pascal", a)
    return mat(linalg.pascal(k).astype(float) if k else np.zeros((0, 0)))


@builtin("hankel")
def _hankel(it, a, n):
    need("hankel", a, 1)
    c = cval(a[0]).flatten()
    return mat(linalg.hankel(c, cval(a[1]).flatten() if len(a) > 1 else None))


@builtin("compan")
def _compan(it, a, n):
    need("compan", a, 1)
    p = cval(a[0]).flatten()
    if p.size < 2:
        return mat(np.zeros((0, 0)))
    if p[0] == 0:
        raise MError("compan : le premier coefficient doit être non nul.")
    return mat(linalg.companion(p))


@builtin("hadamard")
def _hadamard(it, a, n):
    k = size_n("hadamard", a)
    if k < 1 or k & (k - 1):
        raise MError("hadamard : n doit être une puissance de 2 (1, 2, 4, 8…).")
    return mat(linalg.hadamard(k).astype(float))


@builtin("invhilb")
def _invhilb(it, a, n):
    k = size_n("invhilb", a)
    return mat(linalg.invhilbert(k).astype(float) if k else np.zeros((0, 0)))


@builtin("ishermitian")
def _ishermitian(it, a, n):
    need("ishermitian", a, 1)
    A = cval(a[0])
    return bool_(A.shape[0] == A.shape[1] and np.array_equal(A, A.conj().T))


@builtin("bandwidth")
def _bandwidth(it, a, n):
    need("bandwidth", a, 1)
    i, j = np.nonzero(cval(a[0]))
    lower = float(max((i - j).max(), 0)) if i.size else 0.0
    upper = float(max((j - i).max(), 0)) if i.size else 0.0
    return num(lower), num(upper)


@builtin("isbanded")
def _isbanded(it, a, n):
    need("isbanded", a, 3)
    i, j = np.nonzero(cval(a[0]))
    return bool_(not i.size or ((i - j).max() <= scalar(a[1]) and (j - i).max() <= scalar(a[2])))


@builtin("issortedrows")
def _issortedrows(it, a, n):
    need("issortedrows", a, 1)
    A = cval(a[0])
    return bool_(all(tuple(A[k]) <= tuple(A[k + 1]) for k in range(A.shape[0] - 1)))


@builtin("normest")
def _normest(it, a, n):
    need("normest", a, 1)
    A = cval(a[0])
    return num(float(np.linalg.norm(A, 2)) if A.size else 0.0)


@builtin("condest")
def _condest(it, a, n):
    need("condest", a, 1)
    A = cval(a[0])
    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise MError("condest : la matrice doit être carrée.")
    with np.errstate(all="ignore"):
        return num(float(np.linalg.cond(A, 1)))


@builtin("lsqminnorm")
def _lsqminnorm(it, a, n):
    need("lsqminnorm", a, 2)
    return mat(np.linalg.lstsq(cval(a[0]), cval(a[1]), rcond=None)[0])


@builtin("lsqnonneg")
def _lsqnonneg(it, a, n):
    need("lsqnonneg", a, 2)
    from scipy.optimize import nnls
    C, d = real(a[0]), real(a[1]).flatten()
    x, r = nnls(C, d)
    return mat(x.reshape((-1, 1))), num(float(r**2))


@builtin("ldl")
def _ldl(it, a, n):
    need("ldl", a, 1)
    lu, d, _ = linalg.ldl(cval(a[0]))
    return mat(lu), mat(d)


@builtin("schur")
def _schur(it, a, n):
    need("schur", a, 1)
    T, Z = linalg.schur(cval(a[0]))
    return (mat(Z), mat(T)) if n > 1 else mat(T)


@builtin("hess")
def _hess(it, a, n):
    need("hess", a, 1)
    H, Q = linalg.hessenberg(cval(a[0]), calc_q=True)
    return (mat(Q), mat(H)) if n > 1 else mat(H)


@builtin("polyvalm")
def _polyvalm(it, a, n):
    need("polyvalm", a, 2)
    p, A = cval(a[0]).flatten(), cval(a[1])
    if A.shape[0] != A.shape[1]:
        raise MError("polyvalm : la matrice doit être carrée.")
    R = np.zeros_like(A, dtype=np.result_type(A, p))
    for c in p:
        R = R @ A + c * np.eye(A.shape[0])
    return mat(R)


def convolve2(A, B):
    r, c = A.shape[0] + B.shape[0] - 1, A.shape[1] + B.shape[1] - 1
    if A.size * B.size > 50_000_000:
        raise MError("conv2 : matrices trop grandes.")
    out = np.zeros((r, c), dtype=np.result_type(A, B))
    for i in range(B.shape[0]):
        for j in range(B.shape[1]):
            out[i:i + A.shape[0], j:j + A.shape[1]] += B[i, j] * A
    return out


def crop(full, A, B, shape):
    if shape == "full":
        return full
    if shape == "same":
        r0, c0 = B.shape[0] // 2, B.shape[1] // 2
        return full[r0:r0 + A.shape[0], c0:c0 + A.shape[1]]
    if shape == "valid":
        return full[B.shape[0] - 1:A.shape[0], B.shape[1] - 1:A.shape[1]]
    raise MError("La forme doit être 'full', 'same' ou 'valid'.")


@builtin("conv2")
def _conv2(it, a, n):
    need("conv2", a, 2)
    A, B = cval(a[0]), cval(a[1])
    return mat(crop(convolve2(A, B), A, B, text_of(a[2]) if len(a) > 2 else "full"))


@builtin("filter2")
def _filter2(it, a, n):
    need("filter2", a, 2)
    H, X = cval(a[0]), cval(a[1])
    R = H[::-1, ::-1]
    full = convolve2(X, R)
    shape = text_of(a[2]) if len(a) > 2 else "same"
    if shape == "same":
        r0, c0 = (R.shape[0] - 1) - (R.shape[0] - 1) // 2, (R.shape[1] - 1) - (R.shape[1] - 1) // 2
        return mat(full[r0:r0 + X.shape[0], c0:c0 + X.shape[1]])
    return mat(crop(full, X, R, shape))


for _n, _f in {"fft2": np.fft.fft2, "ifft2": np.fft.ifft2}.items():
    def _g(it, a, n, f=_f, name=_n):
        need(name, a, 1)
        r = f(cval(a[0]))
        return mat(r.real if np.iscomplexobj(r) and np.allclose(r.imag, 0, atol=1e-12) else r)
    builtin(_n)(_g)

for _n, _f in {"fftshift": np.fft.fftshift, "ifftshift": np.fft.ifftshift}.items():
    def _g(it, a, n, f=_f, name=_n):
        need(name, a, 1)
        return mat(f(cval(a[0])))
    builtin(_n)(_g)


# ------------------------------------------------------------------ statistiques
def along(a, args, pos):
    x = real(a)
    return x, dim_of(x, args, pos) if x.size else 0


def columns_of(x, d, f):
    """Applique f (vecteur -> vecteur) à chaque colonne (d=0) ou ligne (d=1)."""
    if not x.size:
        return x.copy()
    return np.apply_along_axis(f, d, x)


def window(name, v):
    w = real(v).flatten()
    if w.size == 2:
        return int(w[0]), int(w[1])
    k = integer(v, f"La fenêtre de {name}")
    if k < 1:
        raise MError(f"{name} : la fenêtre doit être un entier positif.")
    return (k // 2, (k - 1) // 2)          # fenêtre paire : centrée entre l'élément précédent et le courant


def moving(name, f):
    @builtin(name)
    def g(it, a, n):
        need(name, a, 2)
        back, fwd = window(name, a[1])
        x, d = along(a[0], a, 2)

        def one(v):
            out = []
            for i in range(v.size):
                w = v[max(0, i - back):i + fwd + 1]
                out.append(f(w))
            return np.array(out)
        with np.errstate(all="ignore"):
            return mat(columns_of(x, d, one))


moving("movmedian", np.median)
moving("movsum", np.sum)
moving("movmax", np.max)
moving("movmin", np.min)
moving("movprod", np.prod)
moving("movstd", lambda w: np.std(w, ddof=1) if w.size > 1 else 0.0)
moving("movvar", lambda w: np.var(w, ddof=1) if w.size > 1 else 0.0)
moving("movmad", lambda w: np.mean(np.abs(w - np.mean(w))))


def reduce(name, f):
    @builtin(name)
    def g(it, a, n):
        need(name, a, 1)
        x, d = along(a[0], a, 1)
        if not x.size:
            return num(np.nan)
        with np.errstate(all="ignore"):
            return num(f(x, d))


reduce("meansq", lambda x, d: np.mean(x**2, axis=d, keepdims=True))


@builtin("mad")
def _mad(it, a, n):
    need("mad", a, 1)
    x = real(a[0])
    median = len(a) > 1 and scalar(a[1]) == 1
    d = dim_of(x, a, 2)
    f = np.median if median else np.mean
    return num(f(np.abs(x - f(x, axis=d, keepdims=True)), axis=d, keepdims=True))


@builtin("trimmean")
def _trimmean(it, a, n):
    need("trimmean", a, 2)
    x, d = along(a[0], a, 2)
    pct = scalar(a[1])
    if not 0 <= pct < 100:
        raise MError("trimmean : le pourcentage doit être entre 0 et 100.")

    def one(v):
        v = np.sort(v[~np.isnan(v)])
        k = int(np.floor(v.size * pct / 200 + 0.5))
        return np.array([np.mean(v[k:v.size - k])])
    r = columns_of(x, d, one)
    return mat(r)


@builtin("detrend")
def _detrend(it, a, n):
    need("detrend", a, 1)
    degree = 1
    if len(a) > 1:
        v = a[1]
        degree = {"constant": 0, "linear": 1}.get(text_of(v).lower()) if isinstance(v, Char) else integer(v)
        if degree is None or degree < 0:
            raise MError("detrend : utilisez 'constant', 'linear' ou un degré entier.")
    x = real(a[0])
    d = dim_of(x, [None], 1) if x.size else 0

    def one(v):
        t = np.arange(v.size)
        ok = ~np.isnan(v)
        if ok.sum() <= degree:
            return v - v
        return v - np.polyval(np.polyfit(t[ok], v[ok], degree), t)
    return mat(columns_of(x, d, one))


def neighbours(v, missing, method, value=0.0):
    out = v.copy()
    good = np.flatnonzero(~missing)
    for i in np.flatnonzero(missing):
        before, after = good[good < i], good[good > i]
        if method == "constant":
            out[i] = value
        elif method == "previous":
            out[i] = v[before[-1]] if before.size else np.nan
        elif method == "next":
            out[i] = v[after[0]] if after.size else np.nan
        elif method in ("nearest", "linear") and good.size:
            if method == "nearest" or good.size < 2:
                out[i] = v[good[np.argmin(np.abs(good - i) - 0.1 * (good > i))]]
            else:
                pair = (before[-1], after[0]) if before.size and after.size else (good[:2] if not before.size else good[-2:])
                p, q = pair
                out[i] = v[p] + (v[q] - v[p]) * (i - p) / (q - p)
        elif method not in ("nearest", "linear"):
            raise MError("Méthode inconnue : constant, previous, next, nearest ou linear.")
    return out


@builtin("fillmissing")
def _fillmissing(it, a, n):
    need("fillmissing", a, 2)
    method = text_of(a[1]).lower()
    value = 0.0
    if method == "constant":
        need("fillmissing", a, 3)
        value = scalar(a[2])
    x = real(a[0])
    d = dim_of(x, [None], 1) if x.size else 0
    return mat(columns_of(x, d, lambda v: neighbours(v, np.isnan(v), method, value))), num(np.isnan(x)).astype(bool)


def outliers(v, method):
    ok = v[~np.isnan(v)]
    if not ok.size:
        return np.zeros(v.shape, dtype=bool), 0.0, 0.0, 0.0
    if method == "median":                                    # défaut Matlab : plus de 3 écarts médians « normalisés »
        c = np.median(ok)
        s = -1 / (np.sqrt(2) * special.erfcinv(1.5)) * np.median(np.abs(ok - c))
        lo, hi = c - 3 * s, c + 3 * s
    elif method == "mean":
        c = ok.mean()
        s = ok.std(ddof=1) if ok.size > 1 else 0.0
        lo, hi = c - 3 * s, c + 3 * s
    elif method == "quartiles":
        q1, q3 = np.quantile(ok, [0.25, 0.75], method="hazen")
        c, lo, hi = (q1 + q3) / 2, q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    else:
        raise MError("Méthode inconnue : median, mean ou quartiles.")
    return (v < lo) | (v > hi), lo, hi, c


def method_of(a, pos):
    return text_of(a[pos]).lower() if len(a) > pos else "median"


@builtin("isoutlier")
def _isoutlier(it, a, n):
    need("isoutlier", a, 1)
    x = real(a[0])
    d = dim_of(x, [None], 1) if x.size else 0
    m = method_of(a, 1)
    return columns_of(x, d, lambda v: outliers(v, m)[0]).astype(bool)


@builtin("rmoutliers")
def _rmoutliers(it, a, n):
    need("rmoutliers", a, 1)
    x = real(a[0])
    if min(x.shape) <= 1:
        flag = outliers(x.flatten(), method_of(a, 1))[0]
        return vec_like(x, x.flatten()[~flag]), vec_like(x, flag).astype(bool)
    flag = np.apply_along_axis(lambda v: outliers(v, method_of(a, 1))[0], 0, x).any(axis=1)
    return mat(x[~flag]), mat(flag.reshape((-1, 1))).astype(bool)


@builtin("filloutliers")
def _filloutliers(it, a, n):
    need("filloutliers", a, 2)
    x = real(a[0])
    d = dim_of(x, [None], 1) if x.size else 0
    m = method_of(a, 2)
    fill = text_of(a[1]).lower() if isinstance(a[1], Char) else "constant"
    value = 0.0 if isinstance(a[1], Char) else scalar(a[1])

    def one(v):
        flag, lo, hi, c = outliers(v, m)
        if fill == "center":
            return np.where(flag, c, v)
        if fill == "clip":
            return np.where(flag, np.clip(v, lo, hi), v)
        return neighbours(v, flag, fill, value)
    return mat(columns_of(x, d, one))


@builtin("smoothdata")
def _smoothdata(it, a, n):
    need("smoothdata", a, 1)
    x = real(a[0])
    d = dim_of(x, [None], 1) if x.size else 0
    method = text_of(a[1]).lower() if len(a) > 1 else "movmean"
    f = {"movmean": np.mean, "movmedian": np.median}.get(method)
    if f is None:
        raise MError("smoothdata : MiniLab gère les méthodes 'movmean' et 'movmedian'.")
    if len(a) <= 2:
        raise MError("smoothdata : donnez la fenêtre, par exemple smoothdata(x, 'movmean', 5). "
                     "MiniLab ne la choisit pas automatiquement.")
    back, fwd = window("smoothdata", a[2])

    def one(v):
        out = []
        for i in range(v.size):
            w = v[max(0, i - back):i + fwd + 1]
            w = w[~np.isnan(w)]
            out.append(f(w) if w.size else np.nan)
        return np.array(out)
    return mat(columns_of(x, d, one))


@builtin("standardizeMissing")
def _standardize(it, a, n):
    need("standardizeMissing", a, 2)
    x = real(a[0]).copy()
    x[np.isin(x, real(a[1]))] = np.nan
    return mat(x)


@builtin("anymissing")
def _anymissing(it, a, n):
    need("anymissing", a, 1)
    if isinstance(a[0], Cell):
        return bool_(any(isinstance(v, Char) and not v.text() for v in a[0].a.flat))
    if isinstance(a[0], Char):
        return bool_(False)
    return bool_(np.isnan(real(a[0])).any())


def random_shape(name, args):
    shape = (1, 1)
    if args:
        v = [integer(x) for x in args] if len(args) > 1 else [int(k) for k in real(args[0]).flatten()]
        shape = (v[0], v[0]) if len(v) == 1 else tuple(v)
    if np.prod([max(k, 0) for k in shape]) > 20_000_000:
        raise MError(f"{name} : tableau trop grand.")
    return tuple(max(k, 0) for k in shape)


def law_random(name, nparam, draw):
    """Tirages aléatoires à partir de rand/randn de MiniLab : rng(graine) les rend reproductibles."""
    @builtin(name)
    def g(it, a, n):
        need(name, a, nparam)
        ps = [real(v) for v in a[:nparam]]
        rest = a[nparam:]
        shape = random_shape(name, rest) if rest else max((p.shape for p in ps), key=np.prod)
        with np.errstate(all="ignore"):
            return mat(draw(shape, *ps))


def _uniform(it_name, shape):
    return np.random.random(shape)


law_random("normrnd", 2, lambda s, mu, sd: np.where(sd >= 0, mu + sd * np.random.standard_normal(s), np.nan))
law_random("unifrnd", 2, lambda s, lo, hi: np.where(hi >= lo, lo + (hi - lo) * np.random.random(s), np.nan))
law_random("exprnd", 1, lambda s, mu: np.where(mu > 0, -mu * np.log1p(-np.random.random(s)), np.nan))
law_random("poissrnd", 1, lambda s, l: np.random.poisson(np.broadcast_to(np.where(l >= 0, l, 0), s)).astype(float))
law_random("binornd", 2, lambda s, k, p: np.random.binomial(np.broadcast_to(k, s).astype(int), np.broadcast_to(p, s)).astype(float))


def sample(name, a):
    need(name, a, 2)
    pop = a[0]
    k = integer(a[1])
    if isinstance(pop, (Char, Cell)):
        items = pop.a.flatten(order="F")
    else:
        x = numeric(pop)
        items = np.arange(1.0, integer(pop) + 1) if x.size == 1 else x.flatten(order="F")
    replace = len(a) > 2 and truth(a[2]) if name == "randsample" else True
    if k < 0 or k > 10_000_000 or (not replace and k > items.size) or (k and not items.size):
        raise MError(f"{name} : nombre de tirages impossible.")
    picked = items[np.random.choice(items.size, k, replace=replace)] if k else items[:0]
    if isinstance(pop, Char):
        return Char(picked.reshape((1, -1)))
    if isinstance(pop, Cell):
        return Cell(picked.reshape((1, -1)))
    return mat(picked.reshape((-1, 1)) if numeric(pop).size == 1 or numeric(pop).shape[1] == 1 else picked.reshape((1, -1)))


builtin("randsample")(lambda it, a, n: sample("randsample", a))
builtin("datasample")(lambda it, a, n: sample("datasample", a))


def law(name, nreq, defaults, f):
    """Loi de probabilité : paramètres facultatifs, scalaires étendus."""
    @builtin(name)
    def g(it, a, n):
        need(name, a, nreq)
        args = [real(v) for v in a] + [np.array([[d]], dtype=float) for d in defaults[len(a) - nreq:]]
        if len(args) != nreq + len(defaults):
            raise MError(f"{name} : nombre d'arguments incorrect (voir « help {name} »).")
        try:
            args = np.broadcast_arrays(*args)
        except ValueError:
            raise MError(f"{name} : les arguments doivent avoir la même taille.")
        with np.errstate(all="ignore"):
            return mat(np.asarray(f(*args), dtype=float))


whole = lambda x: x == np.floor(x)
law("exppdf", 1, (1,), lambda x, m: np.where(m > 0, np.where(x >= 0, np.exp(-x / m) / m, 0), np.nan))
law("expcdf", 1, (1,), lambda x, m: np.where(m > 0, np.where(x >= 0, -np.expm1(-x / m), 0), np.nan))
law("unifpdf", 1, (0, 1), lambda x, a, b: np.where(b > a, np.where((x >= a) & (x <= b), 1 / (b - a), 0), np.nan))
law("unifcdf", 1, (0, 1), lambda x, a, b: np.where(b > a, np.clip((x - a) / (b - a), 0, 1), np.nan))
law("poisspdf", 2, (), lambda x, l: np.where(l >= 0, np.where((x >= 0) & whole(x), np.exp(special.xlogy(x, l) - l - special.gammaln(x + 1)), 0), np.nan))
law("binocdf", 3, (), lambda x, k, p: np.where(x < 0, 0, np.where(x >= k, 1, special.bdtr(np.floor(np.clip(x, 0, k)), k.astype(int), p))))
law("tpdf", 2, (), lambda x, v: np.exp(special.gammaln((v + 1) / 2) - special.gammaln(v / 2)) / np.sqrt(v * np.pi) * (1 + x**2 / v) ** (-(v + 1) / 2))
law("tcdf", 2, (), lambda x, v: special.stdtr(v, x))
law("chi2pdf", 2, (), lambda x, v: np.where(x >= 0, np.exp(special.xlogy(v / 2 - 1, x) - x / 2 - special.gammaln(v / 2) - v / 2 * np.log(2)), 0))
law("chi2inv", 2, (), lambda p, v: special.chdtri(v, 1 - p))
law("fpdf", 3, (), lambda x, a, b: np.where(x >= 0, np.exp(a / 2 * np.log(a / b) + special.xlogy(a / 2 - 1, x) - (a + b) / 2 * np.log1p(a * x / b) - special.betaln(a / 2, b / 2)), 0))
law("fcdf", 3, (), lambda x, a, b: special.fdtr(a, b, np.maximum(x, 0)))
law("finv", 3, (), lambda p, a, b: special.fdtri(a, b, p))
law("geopdf", 2, (), lambda x, p: np.where((x >= 0) & whole(x), p * (1 - p) ** x, 0))
law("lognpdf", 1, (0, 1), lambda x, m, s: np.where(x > 0, np.exp(-0.5 * ((np.log(x) - m) / s) ** 2) / (x * s * np.sqrt(2 * np.pi)), 0))
law("logncdf", 1, (0, 1), lambda x, m, s: np.where(x > 0, special.ndtr((np.log(x) - m) / s), 0))
law("gampdf", 2, (1,), lambda x, a, b: np.where(x >= 0, np.exp(special.xlogy(a - 1, x) - x / b - special.gammaln(a) - a * np.log(b)), 0))
law("betapdf", 3, (), lambda x, a, b: np.where((x >= 0) & (x <= 1), np.exp(special.xlogy(a - 1, x) + special.xlog1py(b - 1, -x) - special.betaln(a, b)), 0))


@builtin("binoinv")
def _binoinv(it, a, n):
    need("binoinv", a, 3)
    y, k, p = np.broadcast_arrays(*(real(v) for v in a[:3]))

    def one(y, k, p):
        if not (0 <= y <= 1 and 0 <= p <= 1 and k >= 0 and k == int(k)):
            return np.nan
        lo, hi = 0, int(k)
        while lo < hi:
            mid = (lo + hi) // 2
            if special.bdtr(mid, int(k), p) >= y - 1e-12:
                hi = mid
            else:
                lo = mid + 1
        return float(lo)
    return mat(np.vectorize(one, otypes=[float])(y, k, p))


@builtin("findgroups")
def _findgroups(it, a, n):
    need("findgroups", a, 1)
    v = a[0]
    if isinstance(v, Cell):
        texts = [text_of(x) for x in v.a.flatten(order="F")]
        names = sorted(set(texts))
        ids = np.array([names.index(t) + 1 for t in texts], dtype=float).reshape(v.a.shape)
        return mat(ids), cell_of([Char.of(t) for t in names], (len(names), 1) if v.a.shape[1] == 1 else (1, len(names)))
    x = real(v)
    values = np.unique(x[~np.isnan(x)])
    ids = np.where(np.isnan(x), np.nan, np.searchsorted(values, x) + 1.0)
    return mat(ids), vec_like(x, values)


@builtin("splitapply")
def _splitapply(it, a, n):
    need("splitapply", a, 3)
    groups = real(a[-1])
    ids = groups.flatten(order="F")
    results = []
    for g in range(1, int(np.nanmax(ids)) + 1 if ids.size else 1):
        keep = ids == g
        if not keep.any():
            raise MError("splitapply : les numéros de groupe doivent être consécutifs à partir de 1.")
        parts = [vec_like(numeric(d), numeric(d).flatten(order="F")[keep]) for d in a[1:-1]]
        r = it.call(a[0], parts, 1)[0]
        if numeric(r).size != 1:
            raise MError("splitapply : la fonction doit renvoyer une seule valeur par groupe.")
        results.append(numeric(r).flat[0])
    return vec_like(groups, np.array(results))


@builtin("tabulate")
def _tabulate(it, a, n):
    need("tabulate", a, 1)
    x = real(a[0]).flatten()
    x = x[~np.isnan(x)]
    values, counts = np.unique(x, return_counts=True)
    table = np.column_stack([values, counts, 100 * counts / max(x.size, 1)])
    if n == 0:
        it.write("   Valeur   Effectif   Pourcentage\n" + "".join(f"{v:9g}{int(c):11d}{p:13.2f}%\n" for v, c, p in table))
        return ()
    return mat(table)


@builtin("normfit")
def _normfit(it, a, n):
    need("normfit", a, 1)
    x = real(a[0]).flatten()
    if x.size < 2:
        raise MError("normfit : il faut au moins deux valeurs.")
    return num(x.mean()), num(x.std(ddof=1))


@builtin("xcorr")
def _xcorr(it, a, n):
    need("xcorr", a, 1)
    x = cval(a[0]).flatten()
    y = cval(a[1]).flatten() if len(a) > 1 else x
    size = max(x.size, y.size)
    x, y = np.pad(x, (0, size - x.size)), np.pad(y, (0, size - y.size))
    r = np.correlate(x, y, "full")
    lags = np.arange(-(size - 1), size, dtype=float)
    return vec_like(cval(a[0]), r), mat(lags.reshape((1, -1)))


# ------------------------------------------------------------------ texte
def cells_map(name, v, f):
    """Applique f(texte) à un texte ou à chaque texte d'un tableau de cellules."""
    if isinstance(v, Cell):
        out = np.empty(v.a.size, dtype=object)
        for i, x in enumerate(v.a.flat):
            out[i] = Char.of(f(text_of(x)))
        return Cell(out.reshape(v.a.shape))
    return Char.of(f(text_of(v, f"{name} : le texte")))


def texts_of(v):
    return [text_of(x) for x in v.a.flat] if isinstance(v, Cell) else [text_of(v)]


@builtin("replace")
def _replace(it, a, n):
    need("replace", a, 3)
    olds, news = texts_of(a[1]), texts_of(a[2])
    if len(news) == 1:
        news *= len(olds)
    if len(news) != len(olds):
        raise MError("replace : autant de nouveaux textes que d'anciens (ou un seul).")
    pattern = "|".join(re.escape(o) for o in olds if o)
    table = dict(zip(olds, news))
    return cells_map("replace", a[0], lambda s: re.sub(pattern, lambda m: table[m.group(0)], s) if pattern else s)


@builtin("join")
def _join(it, a, n):
    need("join", a, 1)
    if not isinstance(a[0], Cell):
        raise MError("join attend un tableau de cellules de textes : join({'a','b'}, '-').")
    sep = unescape(text_of(a[1])) if len(a) > 1 else " "
    return Char.of(sep.join(texts_of(a[0])))


@builtin("split")
def _split(it, a, n):
    need("split", a, 1)
    s = text_of(a[0])
    if len(a) > 1:
        parts = re.split("|".join(re.escape(unescape(d)) for d in texts_of(a[1])), s)
    else:
        parts = re.split(r"\s", s)
    return cell_of([Char.of(p) for p in parts], (len(parts), 1))


@builtin("splitlines")
def _splitlines(it, a, n):
    need("splitlines", a, 1)
    parts = re.split(r"\r\n|\n|\r", text_of(a[0]))
    return cell_of([Char.of(p) for p in parts], (len(parts), 1))


@builtin("compose")
def _compose(it, a, n):
    need("compose", a, 1)
    fmt = text_of(a[0])
    if len(a) == 1:
        return cell_of([Char.of(unescape(fmt))], (1, 1))
    x = numeric(a[1])
    per = len(re.findall(r"%(?!%)", fmt.replace("%%", "")))
    rows = x if x.ndim == 2 and per and x.shape[1] % per == 0 else x.reshape((-1, max(per, 1)))
    out = np.empty((rows.shape[0], rows.shape[1] // max(per, 1)), dtype=object)
    for i in range(out.shape[0]):
        for j in range(out.shape[1]):
            chunk = rows[i:i + 1, j * per:(j + 1) * per]
            out[i, j] = BUILTINS["sprintf"](it, [a[0], mat(chunk)], 1)
    return Cell(out)


@builtin("pad")
def _pad(it, a, n):
    need("pad", a, 1)
    args = list(a[1:])
    width = None
    if args and not isinstance(args[0], Char):
        width = integer(args.pop(0))
    side = "right"
    if args and text_of(args[0]).lower() in ("left", "right", "both"):
        side = text_of(args.pop(0)).lower()
    fill = text_of(args[0]) if args else " "
    if len(fill) != 1:
        raise MError("pad : le caractère de remplissage doit être unique.")
    if width is None:
        width = max(map(len, texts_of(a[0])), default=0)
    if width > 1_000_000:
        raise MError("pad : largeur trop grande.")

    def one(s):
        extra = max(width - len(s), 0)
        if side == "left":
            return fill * extra + s
        if side == "both":
            return fill * (extra // 2) + s + fill * (extra - extra // 2)
        return s + fill * extra
    return cells_map("pad", a[0], one)


@builtin("strjust")
def _strjust(it, a, n):
    need("strjust", a, 1)
    side = text_of(a[1]).lower() if len(a) > 1 else "right"
    if side not in ("left", "right", "center"):
        raise MError("strjust : 'left', 'right' ou 'center'.")
    out = []
    for line in a[0].lines():
        core = line.strip(" ")
        extra = len(line) - len(core)
        left = {"left": 0, "right": extra, "center": extra // 2}[side]
        out.append([ord(c) for c in " " * left + core + " " * (extra - left)])
    return Char(out) if out and out[0] else a[0]


def between(name, s, start, end):
    """Positions (début, fin) du contenu entre deux marqueurs (textes ou positions)."""
    found, at = [], 0
    while True:
        i = s.find(start, at)
        if i < 0 or not start:
            return found
        j = s.find(end, i + len(start))
        if j < 0 or not end:
            return found
        found.append((i + len(start), j))
        at = j + len(end)


def text_result(items):
    return Char.of(items[0]) if len(items) == 1 else cell_of([Char.of(t) for t in items], (len(items), 1))


@builtin("extractBetween")
def _extract_between(it, a, n):
    need("extractBetween", a, 3)
    s = text_of(a[0])
    if not isinstance(a[1], Char):
        i, j = integer(a[1]), integer(a[2])
        if not 1 <= i <= j <= len(s):
            raise MError("extractBetween : positions hors du texte.")
        return Char.of(s[i - 1:j])
    items = [s[i:j] for i, j in between("extractBetween", s, text_of(a[1]), text_of(a[2]))]
    return text_result(items) if items else Cell.empty(0, 1)


@builtin("eraseBetween")
def _erase_between(it, a, n):
    need("eraseBetween", a, 3)
    s = text_of(a[0])
    for i, j in reversed(between("eraseBetween", s, text_of(a[1]), text_of(a[2]))):
        s = s[:i] + s[j:]
    return Char.of(s)


@builtin("replaceBetween")
def _replace_between(it, a, n):
    need("replaceBetween", a, 4)
    s, new = text_of(a[0]), text_of(a[3])
    for i, j in reversed(between("replaceBetween", s, text_of(a[1]), text_of(a[2]))):
        s = s[:i] + new + s[j:]
    return Char.of(s)


def insert(name, after):
    @builtin(name)
    def g(it, a, n):
        need(name, a, 3)
        new = text_of(a[2])
        if isinstance(a[1], Char):
            mark = text_of(a[1])
            return cells_map(name, a[0], lambda s: s.replace(mark, mark + new if after else new + mark) if mark else s)
        k = integer(a[1])

        def one(s):
            if not 1 <= k <= len(s):
                raise MError(f"{name} : position hors du texte.")
            at = k if after else k - 1
            return s[:at] + new + s[at:]
        return cells_map(name, a[0], one)


insert("insertAfter", True)
insert("insertBefore", False)


@builtin("regexptranslate")
def _regexptranslate(it, a, n):
    need("regexptranslate", a, 2)
    op, s = text_of(a[0]).lower(), text_of(a[1])
    if op == "escape":
        return Char.of(re.sub(r"([.^$*+?()\[\]{}\\|])", r"\\\1", s))
    if op == "wildcard":
        return Char.of(s.replace(".", r"\.").replace("*", ".*").replace("?", "."))
    raise MError("regexptranslate : 'escape' ou 'wildcard'.")


# ------------------------------------------------------------------ programmation et vérifications
def check(name, ok, what):
    @builtin(name)
    def g(it, a, n):
        need(name, a, 1)
        if not ok(a[0]):
            raise MError(f"{name} : la valeur doit {what}.")
        return ()


def numbers(v):
    return isinstance(v, np.ndarray)


def all_of(f):
    return lambda v: numbers(v) and bool(np.all(f(np.asarray(v, dtype=complex if np.iscomplexobj(v) else float))))


check("mustBeNumeric", lambda v: numbers(v) and v.dtype != bool, "être numérique")
check("mustBePositive", all_of(lambda x: np.real(x) > 0), "être strictement positive")
check("mustBeNonnegative", all_of(lambda x: np.real(x) >= 0), "être positive ou nulle")
check("mustBeInteger", all_of(lambda x: np.isfinite(x) & (x == np.round(x))), "être entière")
check("mustBeFinite", all_of(np.isfinite), "être finie (ni Inf ni NaN)")
check("mustBeReal", lambda v: not np.iscomplexobj(v) and isinstance(v, (np.ndarray, Char)), "être réelle")
check("mustBeNonempty", lambda v: 0 not in size_of(v), "ne pas être vide")
check("mustBeVector", lambda v: len(size_of(v)) == 2 and 1 in size_of(v), "être un vecteur")
check("mustBeText", lambda v: isinstance(v, Char) or (isinstance(v, Cell) and all(isinstance(x, Char) for x in v.a.flat)), "être un texte")


@builtin("mustBeMember")
def _mustbemember(it, a, n):
    need("mustBeMember", a, 2)
    if isinstance(a[0], Char):
        ok = text_of(a[0]) in texts_of(a[1])
    else:
        ok = bool(np.isin(real(a[0]), real(a[1])).all())
    if not ok:
        raise MError("mustBeMember : la valeur ne fait pas partie des choix permis.")
    return ()


for _n, _v in {"ispc": os.name == "nt", "isunix": os.name != "nt", "ismac": os.uname().sysname == "Darwin" if hasattr(os, "uname") else False,
               "isdeployed": False}.items():
    builtin(_n)(lambda it, a, n, v=_v: bool_(v))

builtin("namelengthmax")(lambda it, a, n: num(63.0))
builtin("tempdir")(lambda it, a, n: Char.of(tempfile.gettempdir() + os.sep))
builtin("tempname")(lambda it, a, n: Char.of(os.path.join(tempfile.gettempdir(), "tp" + uuid.uuid4().hex)))


# ------------------------------------------------------------------ cellules, structures, JSON, archives
@builtin("mat2cell")
def _mat2cell(it, a, n):
    need("mat2cell", a, 2)
    A = a[0].a if isinstance(a[0], Cell) else numeric(a[0])
    rows = [int(k) for k in real(a[1]).flatten()]
    cols = [int(k) for k in real(a[2]).flatten()] if len(a) > 2 else [A.shape[1]]
    if sum(rows) != A.shape[0] or sum(cols) != A.shape[1] or min(rows + cols) < 0:
        raise MError("mat2cell : la somme des tailles doit égaler la taille de la matrice.")
    out = np.empty((len(rows), len(cols)), dtype=object)
    r = 0
    for i, h in enumerate(rows):
        c = 0
        for j, w in enumerate(cols):
            out[i, j] = A[r:r + h, c:c + w].copy()
            c += w
        r += h
    return Cell(out)


def to_json(v):
    if isinstance(v, Char):
        lines = v.lines()
        return lines[0] if len(lines) == 1 else ("" if not v.a.size else lines)
    if isinstance(v, StructArray):
        return [to_json(x) for x in v.a.flat]
    if isinstance(v, Struct):
        return {k: to_json(x) for k, x in v.f.items()}
    if isinstance(v, Cell):
        return [to_json(x) for x in v.a.flat]
    if isinstance(v, np.ndarray):
        if np.iscomplexobj(v):
            raise MError("jsonencode : les nombres complexes ne sont pas acceptés.")
        def plain(x):
            if isinstance(x, list):
                return [plain(y) for y in x]
            if isinstance(x, float):
                return None if x != x or x in (float("inf"), float("-inf")) else (int(x) if x.is_integer() and abs(x) < 2**53 else x)
            return x
        if v.size == 1:
            return plain(v.item())
        return plain((v.flatten() if 1 in v.shape or not v.size else v).tolist())
    raise MError(f"jsonencode : la classe « {class_of(v)} » n'est pas acceptée.")


def from_json(v):
    if v is None:
        return np.zeros((0, 0))
    if isinstance(v, bool):
        return bool_(v)
    if isinstance(v, (int, float)):
        return num(float(v))
    if isinstance(v, str):
        return Char.of(v)
    if isinstance(v, dict):
        return Struct({re.sub(r"\W", "_", k) if k[:1].isalpha() else "x" + re.sub(r"\W", "_", k): from_json(x) for k, x in v.items()})
    if not v:
        return np.zeros((0, 0))
    if all(isinstance(x, (int, float)) and not isinstance(x, bool) or x is None for x in v):
        return mat(np.array([np.nan if x is None else x for x in v], dtype=float).reshape((-1, 1)))
    if all(isinstance(x, list) and len(x) == len(v[0]) and x and all(isinstance(y, (int, float)) for y in x) for x in v):
        return mat(np.array(v, dtype=float))
    if all(isinstance(x, dict) and x.keys() == v[0].keys() for x in v):
        items = np.empty((len(v), 1), dtype=object)
        for i, x in enumerate(v):
            items[i, 0] = from_json(x)
        return StructArray(items)
    return cell_of([from_json(x) for x in v], (len(v), 1))


@builtin("jsonencode")
def _jsonencode(it, a, n):
    need("jsonencode", a, 1)
    return Char.of(json.dumps(to_json(a[0]), ensure_ascii=False, separators=(",", ":")))


@builtin("jsondecode")
def _jsondecode(it, a, n):
    need("jsondecode", a, 1)
    try:
        return from_json(json.loads(text_of(a[0])))
    except ValueError:
        raise MError("jsondecode : ce texte n'est pas du JSON valide.")
    except RecursionError:
        raise MError("jsondecode : données trop imbriquées.")


@builtin("readlines")
def _readlines(it, a, n):
    need("readlines", a, 1)
    path = path_of(it, a[0])
    if not os.path.isfile(path) or os.path.getsize(path) > 20_000_000:
        raise MError(f"readlines : fichier introuvable ou trop gros « {text_of(a[0])} ».")
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        lines = f.read().split("\n")
    return cell_of([Char.of(t) for t in lines], (len(lines), 1))


@builtin("writelines")
def _writelines(it, a, n):
    need("writelines", a, 2)
    path = path_of(it, a[1])
    check_write(path)
    if os.path.exists(path) and str(it.read(f"« {os.path.basename(path)} » existe déjà. Remplacer ? (o/n) ")).strip().lower() not in ("o", "oui", "y", "yes"):
        it.write("Écriture annulée.\n")
        return ()
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(t + "\n" for t in texts_of(a[0])))
    except OSError as e:
        raise MError(f"writelines : écriture impossible ({e.strerror}).")
    return ()


@builtin("zip")
def _zip(it, a, n):
    need("zip", a, 2)
    target = path_of(it, a[0])
    if not target.lower().endswith(".zip"):
        target += ".zip"
    check_write(target)
    if os.path.exists(target) and str(it.read(f"« {os.path.basename(target)} » existe déjà. Remplacer ? (o/n) ")).strip().lower() not in ("o", "oui", "y", "yes"):
        it.write("Archive annulée.\n")
        return ()
    sources = [os.path.abspath(os.path.join(it.cwd, t)) for t in texts_of(a[1])]
    if any(not os.path.isfile(s) for s in sources):
        raise MError("zip : un des fichiers à archiver est introuvable.")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for s in sources:
            z.write(s, os.path.basename(s))
    return ()


@builtin("unzip")
def _unzip(it, a, n):
    need("unzip", a, 1)
    source = path_of(it, a[0])
    folder = path_of(it, a[1]) if len(a) > 1 else it.cwd
    try:
        with zipfile.ZipFile(source) as z:
            items = [i for i in z.infolist() if not i.is_dir()]
            if len(items) > 2000 or sum(i.file_size for i in items) > 200_000_000:
                raise MError("unzip : archive trop grosse.")
            root = os.path.realpath(folder)
            targets = []
            for i in items:                              # tout est contrôlé avant d'écrire le premier fichier
                t = os.path.realpath(os.path.join(root, i.filename))
                if not t.startswith(root + os.sep):
                    raise MError("unzip : archive refusée (un fichier sortirait du dossier).")
                check_write(t)
                targets.append((i, t))
            if any(os.path.exists(t) for _, t in targets) and str(it.read("Des fichiers existent déjà. Les remplacer ? (o/n) ")).strip().lower() not in ("o", "oui", "y", "yes"):
                it.write("Extraction annulée.\n")
                return ()
            for i, t in targets:
                os.makedirs(os.path.dirname(t), exist_ok=True)
                with z.open(i) as src, open(t, "wb") as out:
                    out.write(src.read())
    except (OSError, zipfile.BadZipFile):
        raise MError(f"unzip : impossible de lire « {text_of(a[0])} ».")
    return cell_of([Char.of(t) for _, t in targets], (1, len(targets))) if n else ()


# ---- surfaces et aire de polygone ----

def _surface_ou_valeurs(it, x, y, z, nargout):
    """Sans sortie demandée, la surface est dessinée ; sinon on rend les coordonnées."""
    if nargout == 0:
        BUILTINS["surf"](it, [mat(x), mat(y), mat(z)], 0)
        return ()
    return mat(x), mat(y), mat(z)


def _finesse(name, a, k, defaut):
    n = integer(a[k]) if len(a) > k else defaut
    if not 1 <= n <= 1000:
        raise MError(f"{name} : le nombre de faces doit être entre 1 et 1000.")
    return n


@builtin("peaks")
def _peaks(it, a, n):
    if a and numeric(a[0]).size > 1:
        x = real(a[0])
        y = real(a[1]) if len(a) > 1 else x
    else:
        x = y = np.linspace(-3, 3, _finesse("peaks", a, 0, 49))
    if x.size == max(x.shape, default=0):               # vecteurs : on construit la grille
        x, y = np.meshgrid(x.ravel(), y.ravel())
    z = (3 * (1 - x) ** 2 * np.exp(-x ** 2 - (y + 1) ** 2)
         - 10 * (x / 5 - x ** 3 - y ** 5) * np.exp(-x ** 2 - y ** 2)
         - np.exp(-(x + 1) ** 2 - y ** 2) / 3)
    if n == 1:
        return mat(z)
    return _surface_ou_valeurs(it, x, y, z, n)


@builtin("sphere")
def _sphere(it, a, n):
    k = _finesse("sphere", a, 0, 20)
    theta = np.linspace(-np.pi, np.pi, k + 1)
    phi = np.linspace(-np.pi / 2, np.pi / 2, k + 1).reshape(-1, 1)
    return _surface_ou_valeurs(it, np.cos(phi) * np.cos(theta), np.cos(phi) * np.sin(theta), np.sin(phi) * np.ones_like(theta), n)


@builtin("cylinder")
def _cylinder(it, a, n):
    r = real(a[0]).ravel() if a else np.array([1.0, 1.0])
    if r.size == 1:
        r = np.repeat(r, 2)
    theta = np.linspace(0, 2 * np.pi, _finesse("cylinder", a, 1, 20) + 1)
    z = np.linspace(0, 1, r.size).reshape(-1, 1) * np.ones_like(theta)
    return _surface_ou_valeurs(it, r.reshape(-1, 1) * np.cos(theta), r.reshape(-1, 1) * np.sin(theta), z, n)


@builtin("ellipsoid")
def _ellipsoid(it, a, n):
    need("ellipsoid", a, 6)
    xc, yc, zc, rx, ry, rz = (scalar(v) for v in a[:6])
    k = _finesse("ellipsoid", a, 6, 20)
    theta = np.linspace(-np.pi, np.pi, k + 1)
    phi = np.linspace(-np.pi / 2, np.pi / 2, k + 1).reshape(-1, 1)
    return _surface_ou_valeurs(it, xc + rx * np.cos(phi) * np.cos(theta), yc + ry * np.cos(phi) * np.sin(theta),
                               zc + rz * np.sin(phi) * np.ones_like(theta), n)


@builtin("polyarea")
def _polyarea(it, a, n):
    need("polyarea", a, 2)
    x, y = real(a[0]), real(a[1])
    if x.shape != y.shape:
        raise MError("polyarea : x et y doivent avoir la même taille.")
    axe = dim_of(x, a, 2)
    aire = 0.5 * np.abs(np.sum(x * np.roll(y, -1, axe) - np.roll(x, -1, axe) * y, axis=axe, keepdims=True))
    return mat(aire)
