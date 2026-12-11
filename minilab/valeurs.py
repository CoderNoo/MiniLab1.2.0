"""Types de valeurs et affichage.  Un nombre est toujours un tableau numpy à 2 dimensions."""
import re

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


VIDE = np.zeros((0, 0))


class Cell:
    def __init__(self, a):
        self.a = a

    @classmethod
    def empty(cls, r=0, c=0):
        flat = np.empty(r * c, dtype=object)
        flat[:] = [VIDE] * (r * c)      # un tableau 0x0 n'a aucun élément : le partager ne risque rien
        return cls(flat.reshape((r, c)))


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


class ParserObj:
    """inputParser : objet partagé (comme dans MATLAB, deux variables désignent le même analyseur)."""

    def __init__(self):
        self.required, self.optional, self.params = [], [], {}      # (nom, validateur) ; nom -> (défaut, validateur)
        self.function_name, self.keep_unmatched, self.case_sensitive = "", False, False
        self.results, self.unmatched, self.defaults = Struct(), Struct(), []


class TableObj:
    """table : des colonnes nommées de même longueur (nombres, booléens ou textes), comme dans MATLAB.
    Chaque colonne est un tableau n×1, ou une Cell n×1 de textes. Une table se copie à chaque modification."""

    def __init__(self, names=None, cols=None):
        self.names, self.cols = list(names or []), dict(cols or {})

    @property
    def nrows(self):
        return size_of(self.cols[self.names[0]])[0] if self.names else 0

    def copy(self):
        return TableObj(self.names, self.cols)


class MapObj:
    """containers.Map : dictionnaire partagé (comme dans MATLAB, deux variables désignent la même Map)."""

    def __init__(self, key_type="char", value_type="any"):
        self.d, self.key_type, self.value_type = {}, key_type, value_type

    def key(self, k):
        if isinstance(k, Char):
            if self.key_type != "char":
                raise MError("Cette Map attend des clés numériques, pas du texte.")
            return k.text()
        if self.key_type == "char":
            raise MError("Cette Map attend des clés de type texte ('...').")
        return float(numeric(k).flat[0])

    def sorted_keys(self):
        return sorted(self.d)

    def box(self, k):
        return Char.of(k) if isinstance(k, str) else np.array([[k]], dtype=float)


def num(x):
    if type(x) is float:                       # chemin rapide : un nombre Python ordinaire
        return np.array([[x]])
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
    kind = {Cell: "un tableau de cellules", Struct: "une structure", Func: "une fonction", MapObj: "une Map", TableObj: "une table (prenez une colonne : T.nom)"}
    raise MError(f"Opération impossible sur {kind.get(type(v), 'cette valeur')}.")


def size_of(v):
    if isinstance(v, (np.ndarray,)):
        return v.shape
    if isinstance(v, (Char, Cell)):
        return v.a.shape
    if isinstance(v, TableObj):
        return (v.nrows, len(v.names))
    return (1, 1)


def class_of(v):
    if isinstance(v, np.ndarray):
        return "logical" if v.dtype == bool else v.dtype.name if is_int(v) else "double"
    return {StructArray: "struct", Char: "char", Cell: "cell", Struct: "struct", Func: "function_handle",
            MapObj: "containers.Map", ParserObj: "inputParser", TableObj: "table"}[type(v)]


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
FORMATS = ("short", "long", "short e", "long e", "short g", "long g", "bank", "rat", "hex", "+")


def kind_of(fmt):
    """Accepte l'ancien réglage (True/False) comme le nom d'un format."""
    return "long" if fmt is True else "short" if not fmt else fmt


def _digits(fmt):
    return 15 if kind_of(fmt).startswith("long") else 4


def _exp(x, fmt):
    return f"{x:.{_digits(fmt)}e}"


def fmt_scalar(x, long=False, scale=1.0, plain=False):
    fmt = kind_of(long)
    if np.iscomplexobj(x) and x.imag != 0:
        sign = "+" if x.imag >= 0 else "-"
        return f"{fmt_scalar(x.real, fmt)} {sign} {fmt_scalar(abs(x.imag), fmt)}i"
    x = float(np.real(x))
    if np.isnan(x):
        return "NaN"
    if np.isinf(x):
        return "Inf" if x > 0 else "-Inf"
    if fmt == "hex":
        import struct
        return struct.pack(">d", x).hex()
    if fmt == "+":
        return "+" if x > 0 else "-" if x < 0 else " "
    if fmt == "bank":
        return f"{x:.2f}"
    if fmt == "rat":
        from fractions import Fraction
        f = Fraction(x).limit_denominator(10000)
        return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"
    if fmt in ("short g", "long g"):
        return f"{x:.{5 if fmt == 'short g' else 15}g}"
    if fmt in ("short e", "long e"):
        return _exp(x, fmt)
    if scale != 1.0:
        x = x / scale
    elif x == int(x) and abs(x) < 1e10 and not plain:
        return str(int(x))
    if x == 0:
        return "0"
    long_ = fmt == "long"
    magnitude = abs(x)
    if scale == 1.0 and not plain and (magnitude >= (1e5 if long_ else 1e3) or magnitude <= 1e-3):
        return _exp(x, fmt)
    if long_:
        decimals = 15 if magnitude < 10 else max(0, 14 - int(np.floor(np.log10(magnitude))))
        return f"{x:.{decimals}f}"
    return f"{x:.4f}"


def fmt_array(a, long=False, compact=False):
    fmt = kind_of(long)
    if a.size == 0:
        return "     []"
    shown = a[:200, :60]
    scale, prefix, whole = 1.0, "", True
    if a.dtype != bool and fmt in ("short", "long") and not is_int(a):
        finite = np.abs(shown[np.isfinite(shown)]) if not np.iscomplexobj(shown) else np.array([])
        whole = bool(finite.size == 0 or np.all(finite == np.floor(finite)))
        if finite.size and not whole:
            top, low = finite.max(), finite[finite > 0].min() if np.any(finite > 0) else 0
            if top >= 1e3 and fmt == "short" and (low == 0 or top / low < 1e5):
                scale = 10.0 ** int(np.floor(np.log10(top)))
                prefix = f"  1.0e{int(np.log10(scale)):+03d} *\n"
            elif low and top / low >= 1e5 or top >= 1e5:
                fmt = "short e" if fmt == "short" else "long e"
    if is_int(a):
        cells = [[str(int(x)) for x in row] for row in shown]
    else:
        cells = [[fmt_scalar(x, fmt, scale, not whole) if a.dtype != bool else str(int(x)) for x in row] for row in shown]
    widths = [max(len(r[j]) for r in cells) for j in range(len(cells[0]))]
    whole_numbers = a.dtype == bool or is_int(a) or whole and all(re.fullmatch(r"-?\d+", c) for r in cells for c in r)
    w = max(6, max(widths) + 3) if whole_numbers else max(widths) + (4 if fmt == "short" else 3)
    if fmt in ("hex", "+", "bank", "rat", "short g", "long g"):
        w = max(widths) + 3
    per = max(1, 80 // w)
    out = [prefix.rstrip("\n")] if prefix else []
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
    if isinstance(v, ParserObj):
        return "inputParser"
    if isinstance(v, TableObj):
        return f"table {v.nrows}x{len(v.names)}"
    if isinstance(v, MapObj):
        return f"Map ({len(v.d)} clés)"
    if isinstance(v, Func):
        return "@" + v.name if v.name else f"@({','.join(v.params)}) {getattr(v, 'text', '…')}"
    return f"{r}x{c} {class_of(v)}"


def cell_inner(x, long=False):
    """Contenu d'une case, comme MATLAB : {[3]}  {'abc'}  {1×3 double}  {2×2 cell}."""
    r, c = size_of(x)[:2]
    if isinstance(x, Char):
        return "'" + x.text() + "'" if r <= 1 else f"{r}×{c} char"
    if isinstance(x, np.ndarray):
        if x.size == 0:
            return "[]" if x.shape == (0, 0) else f"{r}×{c} {class_of(x)}"
        if x.size == 1:
            return "[" + (str(int(x.flat[0])) if x.dtype == bool else fmt_scalar(x.flat[0], long)) + "]"
        return f"{r}×{c} {class_of(x)}"
    if isinstance(x, Func):
        return summary(x)
    if isinstance(x, ParserObj):
        return "1×1 inputParser"
    if isinstance(x, MapObj):
        return "1×1 containers.Map"
    return f"{r}×{c} {class_of(x)}"


def table_cell_text(col, i, long=False):
    if isinstance(col, Cell):
        item = col.a[i, 0]
        return "'" + item.text() + "'" if isinstance(item, Char) else cell_inner(item, long)
    x = col[i, 0]
    if col.dtype == bool:
        return str(int(x))
    return fmt_scalar(x, long) if long or np.isnan(x) or np.isinf(x) else (str(int(x)) if x == int(x) and abs(x) < 1e15 else f"{x:.5g}")


def table_text(t, long=False):
    """Une table comme MATLAB : titre « 3×2 table », noms de colonnes, soulignement, lignes."""
    r, c = t.nrows, len(t.names)
    if not c:
        return f"  {r}×{c} empty table"
    shown = min(r, 200)
    columns = []
    for name in t.names:
        col = t.cols[name]
        left = isinstance(col, Cell)
        cells = [table_cell_text(col, i, long) for i in range(shown)]
        width = max([len(name)] + [len(x) for x in cells])
        pad = (lambda x: x.ljust(width)) if left else (lambda x: x.rjust(width))
        columns.append((pad(name), "_" * width, [pad(x) for x in cells]))
    lines = ["    ".join(col[0] for col in columns), "    ".join(col[1] for col in columns)]
    lines += ["    ".join(col[2][i] for col in columns) for i in range(shown)]
    if r > shown:
        lines.append(f"    … {r - shown} lignes de plus (utilisez head(T, k) ou T(1:k, :))")
    return f"  {r}×{c} table\n\n" + "\n".join("    " + line for line in lines)


def cell_rows(v, long=False):
    inner = [[cell_inner(v.a[i, j], long) for j in range(v.a.shape[1])] for i in range(v.a.shape[0])]
    widths = [max(len(row[j]) for row in inner) for j in range(v.a.shape[1])]
    return "\n".join("    " + "    ".join("{" + row[j].ljust(widths[j]) + "}" for j in range(len(row))) for row in inner)


def display(v, name=None, long=False, compact=False):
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
        body = (cell_rows(v, long) if not name else f"  {r}×{c} cell array\n\n" + cell_rows(v, long)) if v.a.size else f"  {r}×{c} cell array" if r or c else "     {}"
    elif isinstance(v, TableObj):
        body = table_text(v, long)
    elif isinstance(v, ParserObj):
        body = f"  inputParser with properties:\n\n      FunctionName: {v.function_name or '(aucun)'}\n    KeepUnmatched: {'true' if v.keep_unmatched else 'false'}\n"
    elif isinstance(v, MapObj):
        body = f"  containers.Map with properties:\n\n      Count: {len(v.d)}\n    KeyType: {v.key_type}\n  ValueType: {v.value_type}\n"
    elif isinstance(v, Struct):
        body = "\n".join(f"    {k}: {summary(x, long)}" for k, x in v.f.items())
    else:
        body = "    " + summary(v)
    return (f"{head}\n{body}" if compact else f"{head}\n{body}\n") if name else body
