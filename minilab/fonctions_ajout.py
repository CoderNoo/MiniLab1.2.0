"""Fonctions MATLAB ajoutées en 1.2.9 (numpy seulement : disponibles par simple mise à jour)."""
import math

import numpy as np

from .analyse import MError
from .valeurs import Char, Cell, num, numeric, scalar, integer, text_of, cast_int
from .fonctions import BUILTINS, builtin, elementwise
from .fonctions_plus import _char, bool_, row


@builtin("strvcat", "S = strvcat('a', 'bcd')")
def _strvcat(it, a, n):
    """Comme char, mais les textes vides sont ignorés."""
    kept = []
    for v in a:
        if isinstance(v, Cell):
            kept += [x for x in v.a.flatten(order="F") if not (isinstance(x, Char) and x.a.size == 0)]
        elif not (isinstance(v, Char) and v.a.size == 0):
            kept.append(v)
    return _char(it, kept, 1)


@builtin("permute", "B = permute(A, [2 1])")
def _permute(it, a, n):
    order = [int(x) for x in numeric(a[1]).flatten()]
    if sorted(order) not in ([1, 2], [1, 2, 3]) or len(order) < 2:
        raise MError("permute : l'ordre doit être une permutation de 1, 2 (MiniLab travaille en 2 dimensions).")
    if order[:2] == [1, 2]:
        return a[0]
    v = a[0]
    return type(v)(v.a.T) if isinstance(v, (Char, Cell)) else num(numeric(v).T)


builtin("issquare", "issquare(A)")(lambda it, a, n: bool_(numeric(a[0]).ndim == 2 and numeric(a[0]).shape[0] == numeric(a[0]).shape[1]))
builtin("newline", "newline")(lambda it, a, n: Char.of("\n"))
builtin("strlength", "n = strlength(s)")(lambda it, a, n: num(np.array(len(text_of(a[0])))) if not isinstance(a[0], Cell)
                                         else num(np.array([len(text_of(x)) for x in a[0].a.flatten(order="F")], dtype=float).reshape(a[0].a.shape)))


def along(a, args, pos=1):
    d = integer(args[pos]) - 1 if len(args) > pos else (1 if a.shape[0] == 1 else 0)
    return d


@builtin("iqr", "r = iqr(x)")
def _iqr(it, a, n):
    x = numeric(a[0]).astype(float)
    d = along(x, a)
    # même définition que MATLAB : quartiles par interpolation à partir des rangs (k - 0.5) / n
    s = np.sort(x, axis=d)
    m = x.shape[d]
    def pick(p):
        r = np.interp(p, (np.arange(m) + 0.5) / m * 100, np.arange(m))
        lo, hi = int(np.floor(r)), int(np.ceil(r))
        w = r - lo
        return np.take(s, lo, axis=d) * (1 - w) + np.take(s, hi, axis=d) * w
    return num(np.expand_dims(pick(75) - pick(25), d))


@builtin("zscore", "z = zscore(x)")
def _zscore(it, a, n):
    x = numeric(a[0]).astype(float)
    d = along(x, a, 2)
    sd = np.std(x, axis=d, ddof=1, keepdims=True) if x.shape[d] > 1 else np.zeros_like(x)
    sd = np.where(sd == 0, 1, sd)
    return num((x - np.mean(x, axis=d, keepdims=True)) / sd)


@builtin("rescale", "B = rescale(A, l, u)")
def _rescale(it, a, n):
    x = numeric(a[0]).astype(float)
    lo, hi = (scalar(a[1]), scalar(a[2])) if len(a) >= 3 else (0.0, 1.0)
    span = np.nanmax(x) - np.nanmin(x)
    unit = (x - np.nanmin(x)) / span if span else np.zeros_like(x)
    return num(lo + unit * (hi - lo))


elementwise("erfc", np.vectorize(math.erfc, otypes=[float]), "")
elementwise("exp2", lambda x: np.exp2(x), "")


@builtin("toeplitz", "T = toeplitz(c, r)")
def _toeplitz(it, a, n):
    c = numeric(a[0]).flatten()
    r = numeric(a[1]).flatten() if len(a) > 1 else c
    out = np.zeros((c.size, r.size), dtype=c.dtype if len(a) == 1 else float)
    for i in range(c.size):
        for j in range(r.size):
            out[i, j] = c[i - j] if i >= j else r[j - i]
    return num(out)


@builtin("vander", "V = vander(c)")
def _vander(it, a, n):
    c = numeric(a[0]).flatten().astype(float)
    return num(np.vander(c, c.size))


@builtin("hilb", "H = hilb(n)")
def _hilb(it, a, n):
    k = integer(a[0])
    i = np.arange(1, k + 1)
    return num(1.0 / (i[:, None] + i[None, :] - 1))


@builtin("cast", "B = cast(A, 'int8')")
def _cast(it, a, n):
    return it.call_name(text_of(a[1]), [a[0]], 1)[0]


@builtin("fdisp", "fdisp(fid, x)")
def _fdisp(it, a, n):
    it.call_name("disp", [a[1]], 0)
    return None
