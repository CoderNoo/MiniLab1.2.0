"""Fonctions MATLAB ajoutées en 1.2.9 (numpy seulement : disponibles par simple mise à jour)."""
import math

import numpy as np

from .analyse import MError
from .protection import check_write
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


# ------------------------------------------------------------------ lecture de fichiers de données
import csv
import os

from .valeurs import Struct
from .fonctions_plus import path_of, write_numbers, read_numbers


def read_rows(it, name, delimiter=None, limit=5_000_000):
    path = path_of(it, name)
    if not os.path.isfile(path):
        raise MError(f"Fichier introuvable : {path}")
    if os.path.getsize(path) > limit:
        raise MError("Fichier trop gros (plus de 5 Mo).")
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        text = f.read()
    lines = [l for l in text.splitlines() if l.strip()]
    if delimiter is None:
        first = lines[0] if lines else ""
        delimiter = max(",;\t|", key=lambda c: first.count(c)) if any(c in first for c in ",;\t|") else (" " if " " in first.strip() else ",")
    rows = [[c.strip() for c in r] for r in csv.reader(lines, delimiter=delimiter)]
    return rows, delimiter


def to_value(cell, decimal_comma):
    try:
        return num(np.array(float(cell.replace(",", ".") if decimal_comma else cell)))
    except ValueError:
        return Char.of(cell)


def rows_to_cell(rows, delimiter):
    width = max((len(r) for r in rows), default=0)
    out = Cell.empty(len(rows), width)
    for i, r in enumerate(rows):
        for j in range(width):
            out.a[i, j] = to_value(r[j], delimiter == ";") if j < len(r) else num(np.array(np.nan))
    return out


@builtin("readcell", "C = readcell('donnees.csv')")
def _readcell(it, a, n):
    rows, delimiter = read_rows(it, a[0])
    return rows_to_cell(rows, delimiter)


@builtin("dlmread", "A = dlmread('donnees.txt', ';')")
def _dlmread(it, a, n):
    delimiter = text_of(a[1]).replace("\\t", "\t") if len(a) > 1 else None
    rows, delimiter = read_rows(it, a[0], delimiter)
    width = max((len(r) for r in rows), default=0)
    def one(c):
        try:
            return float(c.replace(",", ".") if delimiter == ";" else c)
        except ValueError:
            return 0.0
    return num(np.array([[one(r[j]) if j < len(r) else 0.0 for j in range(width)] for r in rows]).reshape(len(rows), width))


@builtin("dlmwrite", "dlmwrite('donnees.txt', A, ';')")
def _dlmwrite(it, a, n):
    delimiter = text_of(a[2]).replace("\\t", "\t") if len(a) > 2 else ","
    path = path_of(it, a[0])
    check_write(path)
    try:
        with open(path, "w", encoding="utf-8") as f:
            for r in numeric(a[1]):
                f.write(delimiter.join(f"{v.real:.15g}" for v in r) + "\n")
    except OSError as e:
        raise MError(f"Enregistrement impossible : {e.strerror}")


@builtin("writecell", "writecell(C, 'donnees.csv')")
def _writecell(it, a, n):
    path = path_of(it, a[1])
    check_write(path)
    try:
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            for r in a[0].a:
                w.writerow([x.text() if isinstance(x, Char) else f"{float(numeric(x).flat[0].real):.15g}" for x in r])
    except OSError as e:
        raise MError(f"Enregistrement impossible : {e.strerror}")


@builtin("importdata", "A = importdata('donnees.csv')")
def _importdata(it, a, n):
    """Nombres seuls : une matrice. Avec une ligne d'en-têtes : une structure (data, textdata, colheaders)."""
    rows, delimiter = read_rows(it, a[0])
    if not rows:
        return np.zeros((0, 0))
    head = rows[0]
    header = all(not _is_number(c, delimiter) for c in head) and len(rows) > 1
    body = rows[1:] if header else rows
    data = num(np.array([[float(c.replace(",", ".") if delimiter == ";" else c) if _is_number(c, delimiter) else np.nan
                          for c in r] + [np.nan] * (len(head) - len(r)) for r in body]).reshape(len(body), len(head)))
    if not header:
        return data
    names = Cell.empty(1, len(head))
    for j, c in enumerate(head):
        names.a[0, j] = Char.of(c)
    return Struct({"data": data, "textdata": names, "colheaders": names})


def _is_number(cell, delimiter):
    try:
        float(cell.replace(",", ".") if delimiter == ";" else cell)
        return True
    except ValueError:
        return False
