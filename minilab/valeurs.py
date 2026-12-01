"""Types de valeurs et affichage.  Un nombre est toujours un tableau numpy à 2 dimensions."""
import numpy as np
from .analyse import MError


class Char:
    def __init__(self, codes):
        self.a = np.atleast_2d(np.asarray(codes, dtype=float))

    @classmethod
    def of(cls, text):
        if text == "":
            return cls(np.zeros((0, 0)))
        return cls([[ord(c) for c in text]])

    def text(self):
        return "".join(chr(int(c)) for c in self.a.flatten(order="F"))

    def lines(self):
        return ["".join(chr(int(c)) for c in row) for row in self.a]


class Cell:
    def __init__(self, a):
        self.a = a

    @classmethod
    def empty(cls, r=0, c=0):
        a = np.empty((r, c), dtype=object)
        for i in np.ndindex(a.shape):
            a[i] = np.zeros((0, 0))
        return cls(a)


class Struct:
    def __init__(self, fields=None):
        self.f = dict(fields or {})


class StructArray(Cell):
    """Tableau de structures : s(2).nom. Chaque case de « a » est une Struct."""


class Integer(np.ndarray):
    """Marque les types entiers voulus par l'utilisateur (int8, uint8…). Un tableau d'entiers
    produit en interne par numpy reste un « double », comme dans MATLAB."""


def is_int(v):
    return isinstance(v, Integer) and v.dtype.kind in "iu"


def cast_int(x, dtype):
    """Conversion entière de MATLAB : arrondi (0,5 s'éloigne de zéro) puis saturation ; NaN vaut 0."""
    info = np.iinfo(dtype)
    x = np.real(np.asarray(x)).astype(float)
    x = np.where(np.isnan(x), 0.0, x)
    x = np.sign(x) * np.floor(np.abs(x) + 0.5)
    return np.clip(x, info.min, info.max).astype(dtype).view(Integer)


class Func:
    """Référence de fonction (@sin) ou fonction anonyme (@(x) x.^2)."""

    def __init__(self, name=None, params=None, body=None, captured=None):
        self.name, self.params, self.body, self.captured = name, params, body, captured or {}


def num(x):
    a = np.asanyarray(x)
    if not (is_int(a) or a.dtype.kind in "bc"):
        a = np.asarray(a).astype(float)
    if a.ndim < 2:
        a = a.reshape((1, -1)) if a.ndim == 1 else a.reshape((1, 1))
    return a


def numeric(v):
    """Convertit une valeur en tableau utilisable dans un calcul."""
    if isinstance(v, np.ndarray):
        return v.astype(float) if v.dtype == bool else v
    if isinstance(v, Char):
        return v.a
    kind = {Cell: "un tableau de cellules", Struct: "une structure", Func: "une fonction"}
    raise MError(f"Opération impossible sur {kind.get(type(v), 'cette valeur')}.")


def size_of(v):
    if isinstance(v, (np.ndarray,)):
        return v.shape
    if isinstance(v, (Char, Cell)):
        return v.a.shape
    return (1, 1)


def class_of(v):
    if isinstance(v, np.ndarray):
        return "logical" if v.dtype == bool else v.dtype.name if is_int(v) else "double"
    return {StructArray: "struct", Char: "char", Cell: "cell", Struct: "struct", Func: "function_handle"}[type(v)]


def scalar(v, what="La valeur"):
    a = numeric(v)
    if a.size != 1:
        raise MError(f"{what} doit être un scalaire.")
    x = a.flat[0]
    return x.real


def integer(v, what="La valeur"):
    x = scalar(v, what)
    if not np.isfinite(x) or x != int(x):
        raise MError(f"{what} doit être un entier.")
    return int(x)


def text_of(v, what="L'argument"):
    if isinstance(v, Char):
        return v.text()
    raise MError(f"{what} doit être une chaîne de caractères.")


def truth(v):
    a = numeric(v)
    return a.size > 0 and bool(np.all(a != 0))


# ---------------------------------------------------------------- affichage
def fmt_scalar(x, long=False):
    if np.iscomplexobj(x) and x.imag != 0:
        sign = "+" if x.imag >= 0 else "-"
        return f"{fmt_scalar(x.real, long)} {sign} {fmt_scalar(abs(x.imag), long)}i"
    x = float(np.real(x))
    if np.isnan(x):
        return "NaN"
    if np.isinf(x):
        return "Inf" if x > 0 else "-Inf"
    if x == int(x) and abs(x) < 1e10:
        return str(int(x))
    if x != 0 and (abs(x) >= 1e5 or abs(x) < 1e-3):
        return f"{x:.15e}" if long else f"{x:.4e}"
    return f"{x:.15f}" if long else f"{x:.4f}"


def fmt_array(a, long=False):
    if a.size == 0:
        return "     []"
    shown = a[:200, :60]
    cells = [[fmt_scalar(x, long) if a.dtype != bool else str(int(x)) for x in row] for row in shown]
    widths = [max(len(r[j]) for r in cells) for j in range(len(cells[0]))]
    w = max(widths) + 3
    per = max(1, 80 // w)
    out = []
    for start in range(0, shown.shape[1], per):
        if shown.shape[1] > per:
            out.append(f"  Colonnes {start + 1} à {min(start + per, shown.shape[1])}")
        out += ["".join(c.rjust(w) for c in r[start:start + per]) for r in cells]
    if a.shape != shown.shape:
        out.append(f"  … (affichage tronqué, taille {a.shape[0]}x{a.shape[1]})")
    return "\n".join(out)


def summary(v, long=False):
    """Résumé court pour l'espace de travail et les cellules."""
    r, c = size_of(v)[:2]
    if isinstance(v, Char) and r <= 1:
        t = v.text()
        return "'" + (t if len(t) <= 40 else t[:40] + "…") + "'"
    if isinstance(v, np.ndarray) and 0 < v.size <= 8 and r == 1:
        items = " ".join(fmt_scalar(x, long) for x in v[0])
        return items if v.size == 1 else f"[{items}]"
    if isinstance(v, np.ndarray) and v.size == 0:
        return "[]"
    if isinstance(v, Func):
        return "@" + v.name if v.name else f"@({','.join(v.params)}) {getattr(v, 'text', '…')}"
    return f"{r}x{c} {class_of(v)}"


def display(v, name=None, long=False):
    head = f"{name} =" if name else ""
    if isinstance(v, np.ndarray):
        if v.size == 1:
            s = str(int(v.flat[0])) if v.dtype == bool else fmt_scalar(v.flat[0], long)
            return f"{head} {s}" if name else f"   {s}"
        body = fmt_array(v, long)
    elif isinstance(v, Char):
        if v.a.shape[0] <= 1:
            return f"{head} {v.text()}" if name else v.text()
        body = "\n".join(v.lines())
    elif isinstance(v, StructArray):
        r, c = v.a.shape
        fields = v.a.flat[0].f if v.a.size else {}
        body = f"  {r}x{c} struct array with fields:\n" + "\n".join(f"    {k}" for k in fields)
    elif isinstance(v, Cell):
        r, c = v.a.shape
        body = "\n".join(f"  {{{i + 1},{j + 1}}}  {summary(v.a[i, j], long)}"
                         for i in range(r) for j in range(c)) or "     {}"
    elif isinstance(v, Struct):
        body = "\n".join(f"    {k}: {summary(x, long)}" for k, x in v.f.items())
    else:
        body = "    " + summary(v)
    return f"{head}\n{body}\n" if name else body
