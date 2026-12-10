"""Fonctions de texte appliquées à une cellule (1.3.0) : strcmp({'a','b'}, 'b'), contains, strrep, strcat…
Sans cellule, chaque fonction se comporte exactement comme avant (l'ancienne version est appelée telle quelle)."""
import numpy as np

from .analyse import MError
from .valeurs import Char, Cell, num, numeric, text_of
from .fonctions import BUILTINS
from .fonctions_plus import bool_, cell_of


def cells_of(x):
    return x.a.flatten(order="F") if isinstance(x, Cell) else None


def same_shape(cells):
    """Forme du résultat quand plusieurs cellules sont combinées (une cellule 1×1 se répète)."""
    shapes = {c.a.shape for c in cells if c.a.size != 1}
    if len(shapes) > 1:
        raise MError("Les cellules doivent avoir la même taille.")
    return shapes.pop() if shapes else cells[0].a.shape


def item(x, k, shape_cells):
    if isinstance(x, Cell):
        flat = x.a.flatten(order="F")
        return flat[0] if flat.size == 1 else flat[k]
    return x


def pair_wrap(name, extra=0):
    """strcmp & co : cellule contre texte, texte contre cellule, ou cellule contre cellule."""
    original = BUILTINS[name]

    def f(it, a, n):
        if not any(isinstance(v, Cell) for v in a[:2]):
            return original(it, a, n)
        cells = [v for v in a[:2] if isinstance(v, Cell)]
        shape = same_shape(cells)
        total = int(np.prod(shape))
        out = np.zeros(total, dtype=bool)
        for k in range(total):
            x, y = item(a[0], k, cells), item(a[1], k, cells)
            if isinstance(x, Char) and isinstance(y, Char):
                out[k] = bool(np.all(numeric(original(it, [x, y] + list(a[2:]), 1)) != 0))
        return num(out.reshape(shape, order="F"))
    BUILTINS[name] = f


for _name in ("strcmp", "strcmpi", "strncmp", "strncmpi"):
    pair_wrap(_name)


def find_wrap(name, test):
    """startsWith, endsWith, contains : un texte ou une cellule de textes ; plusieurs motifs = « l'un d'eux »."""
    original = BUILTINS[name]

    def f(it, a, n):
        if not isinstance(a[0], Cell) and not (len(a) > 1 and isinstance(a[1], Cell)):
            return original(it, a, n)
        texts = a[0] if isinstance(a[0], Cell) else None
        patterns = [text_of(p) for p in (cells_of(a[1]) if isinstance(a[1], Cell) else [a[1]])]
        ignore = any(isinstance(v, Char) and v.text().lower() == "ignorecase" for v in a[2:])
        if ignore:
            patterns = [p.lower() for p in patterns]

        def one(s):
            s = text_of(s).lower() if ignore else text_of(s)
            return any(test(s, p) for p in patterns)
        if texts is None:
            return bool_(one(a[0]))
        out = np.array([one(v) if isinstance(v, Char) else False for v in cells_of(texts)], dtype=bool)
        return num(out.reshape(texts.a.shape, order="F"))
    BUILTINS[name] = f


find_wrap("startsWith", lambda s, p: s.startswith(p))
find_wrap("endsWith", lambda s, p: s.endswith(p))
find_wrap("contains", lambda s, p: p in s)


def map_wrap(name, kind):
    """Applique la fonction à chaque élément texte d'une cellule (premier argument)."""
    original = BUILTINS[name]

    def f(it, a, n):
        if not a or not isinstance(a[0], Cell):
            return original(it, a, n)
        results = []
        for v in cells_of(a[0]):
            if not isinstance(v, Char):
                raise MError(f"{name} : la cellule ne doit contenir que des textes.")
            r = original(it, [v] + list(a[1:]), 1)
            results.append(r if not isinstance(r, (list, tuple)) else r[0])
        if kind == "numeric":
            return num(np.array([float(numeric(r).flat[0]) for r in results]).reshape(a[0].a.shape, order="F"))
        box = np.empty(len(results), dtype=object)
        for k, r in enumerate(results):
            box[k] = r
        return Cell(box.reshape(a[0].a.shape, order="F"))
    BUILTINS[name] = f


map_wrap("strrep", "cell")
map_wrap("strfind", "cell")
map_wrap("str2double", "numeric")


_strcat = BUILTINS["strcat"]


def strcat(it, a, n):
    if not any(isinstance(v, Cell) for v in a):
        return _strcat(it, a, n)
    cells = [v for v in a if isinstance(v, Cell)]
    shape = same_shape(cells)
    total = int(np.prod(shape))
    box = np.empty(total, dtype=object)
    for k in range(total):
        parts = []
        for v in a:
            piece = item(v, k, cells)
            if not isinstance(piece, Char):
                raise MError("strcat : les cellules ne doivent contenir que des textes.")
            parts.append(piece.text())
        box[k] = Char.of("".join(parts))
    return Cell(box.reshape(shape, order="F"))


BUILTINS["strcat"] = strcat
