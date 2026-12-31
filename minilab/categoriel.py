"""Valeurs categorical (1.3.7) : des textes pris dans une liste fixe de catégories.

Chaque case garde le numéro de sa catégorie (NaN : <undefined>). La classe suit le modèle des dates
(temps.Temporal), ce qui lui donne l'indexation, la concaténation et la place dans les tables."""
import numpy as np

from .analyse import MError
from .valeurs import Char, Cell, num, numeric
from .temps import Temporal
from .fonctions import BUILTINS, HELP, builtin

UNDEFINED = "<undefined>"


class Categorical(Temporal):
    kind = "categorical"
    dtype = float

    def __init__(self, a, cats=(), ordinal=False):
        super().__init__(a)
        self.cats = list(cats)
        self.ordinal = ordinal

    def new(self, a):
        return Categorical(a, self.cats, self.ordinal)

    def writer(self):
        return lambda c: self.cats[int(c)] if np.isfinite(c) else UNDEFINED


def is_cat(v):
    return isinstance(v, Categorical)


# ------------------------------------------------------------------ construction
def label(x):
    """Nom de catégorie d'un nombre : 3 → '3', 2.5 → '2.5'."""
    return str(int(x)) if x == int(x) else f"{x:g}"


def raw_items(v, who="categorical"):
    """(liste à plat des valeurs ou None si vide, forme). Les textes vides et NaN sont « non définis »."""
    if isinstance(v, Categorical):
        return [None if t == UNDEFINED else t for t in v.texts().flatten(order="F")], v.a.shape
    if isinstance(v, Char):
        return [v.text() or None], (1, 1)
    if isinstance(v, Cell):
        if not all(isinstance(c, Char) for c in v.a.flat):
            raise MError(f"{who} : la liste ne doit contenir que des textes.")
        return [c.text() or None for c in v.a.flatten(order="F")], v.a.shape
    if isinstance(v, np.ndarray):
        flat = v.astype(float).flatten(order="F")
        return [None if np.isnan(x) else float(x) for x in flat], v.shape
    raise MError(f"{who} attend des textes, des nombres ou des booléens.")


def names_list(v, who):
    items, _ = raw_items(v, who)
    if any(x is None for x in items):
        raise MError(f"{who} : un nom de catégorie ne peut pas être vide.")
    return [x if isinstance(x, str) else label(x) for x in items]


def build(items, shape, keys, names, ordinal):
    """keys : valeurs reconnues ; names : nom de chacune (des noms répétés fusionnent les catégories)."""
    cats = list(dict.fromkeys(names))
    code = {k: cats.index(n) for k, n in zip(keys, names)}
    codes = np.array([code.get(x, np.nan) for x in items], dtype=float)
    return Categorical(codes.reshape(shape, order="F"), cats, ordinal)


@builtin("categorical", "c = categorical(x) // categorical(x, valeurs, noms, 'Ordinal', true)")
def _categorical(it, a, n):
    a, ordinal = list(a), False
    k = 1
    while k < len(a):
        if isinstance(a[k], Char) and a[k].text().lower() in ("ordinal", "protected") and k + 1 < len(a):
            if a[k].text().lower() == "ordinal":
                ordinal = bool(numeric(a[k + 1]).flat[0])
            del a[k:k + 2]
        else:
            k += 1
    if not 1 <= len(a) <= 3:
        raise MError("categorical(x), categorical(x, valeurs) ou categorical(x, valeurs, noms).")
    x = a[0]
    items, shape = raw_items(x)
    if len(a) > 1:
        keys = [k for k in raw_items(a[1])[0] if k is not None]
        if len(set(keys)) != len(keys):
            raise MError("categorical : la liste des valeurs contient un doublon.")
    elif isinstance(x, Categorical):
        keys = list(x.cats)
        ordinal = ordinal or x.ordinal
    else:
        keys = sorted({v for v in items if v is not None})
    names = names_list(a[2], "categorical") if len(a) > 2 else [v if isinstance(v, str) else label(v) for v in keys]
    if len(names) != len(keys):
        raise MError(f"categorical : {len(keys)} valeur(s) mais {len(names)} nom(s).")
    return build(items, shape, keys, names, ordinal)


# ------------------------------------------------------------------ opérations
def codes_like(value, model):
    """Codes d'une valeur comparée ou concaténée avec « model » (nom inconnu : NaN)."""
    items, shape = raw_items(value, "La comparaison")
    code = {name: k for k, name in enumerate(model.cats)}
    return np.array([code.get(x, np.nan) for x in items], dtype=float).reshape(shape, order="F")


def operate(op, x, y):
    model = x if is_cat(x) else y
    if op not in ("==", "~=", "<", "<=", ">", ">="):
        raise MError(f"Opération « {op} » impossible sur des catégories.")
    if any(isinstance(v, np.ndarray) for v in (x, y)):
        raise MError("Comparez des catégories à un texte ou à d'autres catégories, pas à un nombre.")
    ordered = op not in ("==", "~=")
    if ordered and not model.ordinal:
        raise MError("« < » et « > » demandent des catégories ordonnées : categorical(..., 'Ordinal', true).")
    if is_cat(x) and is_cat(y):
        if (x.ordinal or y.ordinal) and x.cats != y.cats:
            raise MError("Des catégories ordonnées ne se comparent que si elles ont les mêmes catégories dans le même ordre.")
    a, b = codes_like(x, model), codes_like(y, model)
    try:
        a, b = np.broadcast_arrays(a, b)
    except ValueError:
        raise MError(f"Opération « {op} » : les tailles ne sont pas compatibles.")
    functions = {"==": np.equal, "~=": np.not_equal, "<": np.less, "<=": np.less_equal,
                 ">": np.greater, ">=": np.greater_equal}
    return functions[op](a, b)


def merged(values):
    """Liste commune de catégories de plusieurs valeurs categorical."""
    ordinal = [v for v in values if v.ordinal]
    if ordinal and any(v.cats != ordinal[0].cats or not v.ordinal for v in values):
        raise MError("Des catégories ordonnées ne se réunissent que si toutes ont les mêmes catégories.")
    return list(dict.fromkeys(name for v in values for name in v.cats)), bool(ordinal)


def concat(items, axis):
    values = [v for v in items if is_cat(v)]
    cats, ordinal = merged(values)
    extra = []
    for v in items:
        if not is_cat(v) and not (isinstance(v, np.ndarray) and v.size == 0):
            if not isinstance(v, (Char, Cell)):
                raise MError("Concaténation impossible entre des catégories et des nombres.")
            extra += [x for x in raw_items(v)[0] if x is not None]
    if extra and ordinal and set(extra) - set(cats):
        raise MError("Une valeur ajoutée n'est pas une des catégories ordonnées.")
    model = Categorical(np.zeros((0, 0)), list(dict.fromkeys(cats + extra)), ordinal)
    parts = [codes_like(v, model) for v in items if not (isinstance(v, np.ndarray) and v.size == 0)]
    if len({p.shape[1 - axis] for p in parts}) > 1:
        raise MError("Concaténation impossible : les dimensions ne concordent pas.")
    return model.new(np.concatenate(parts, axis=axis))


def prepare(current, value):
    """Avant t(i) = valeur : (current, value) deviennent deux categorical de mêmes catégories."""
    if not is_cat(current):
        if current is not None and not (isinstance(current, np.ndarray) and current.size == 0):
            raise MError("Seules des catégories peuvent recevoir une valeur categorical.")
        current = Categorical(np.zeros((0, 0)), value.cats, value.ordinal)
    if isinstance(value, np.ndarray):
        raise MError("Cette case attend le nom d'une catégorie (un texte), pas un nombre.")
    names = [x for x in raw_items(value, "L'affectation")[0] if x is not None]
    unknown = [x for x in names if x not in current.cats]
    if unknown and current.ordinal:
        raise MError(f"« {unknown[0]} » n'est pas une des catégories ordonnées (ajoutez-la avec addcats).")
    current = Categorical(current.a, current.cats + list(dict.fromkeys(unknown)), current.ordinal)
    return current, current.new(codes_like(value, current))


# ------------------------------------------------------------------ fonctions
def need(v, who):
    if not is_cat(v):
        raise MError(f"{who} attend des catégories (utilisez categorical).")
    return v


def column_cell(names):
    out = np.empty((len(names), 1), dtype=object)
    for k, name in enumerate(names):
        out[k, 0] = Char.of(name)
    return Cell(out)


def recode(c, cats):
    """Mêmes valeurs, nouvelle liste de catégories (les valeurs retirées deviennent <undefined>)."""
    code = {name: k for k, name in enumerate(cats)}
    table = np.array([code.get(name, np.nan) for name in c.cats] + [np.nan])
    index = np.where(np.isfinite(c.a), c.a, len(c.cats)).astype(int)
    return Categorical(table[index].reshape(c.a.shape), cats, c.ordinal)


def counts(c):
    flat = c.a[np.isfinite(c.a)].astype(int)
    return np.bincount(flat, minlength=len(c.cats)).astype(float)


@builtin("categories", "noms = categories(c)")
def _categories(it, a, n):
    return column_cell(need(a[0], "categories").cats)


@builtin("countcats", "n = countcats(c)")
def _countcats(it, a, n):
    c = need(a[0], "countcats")
    out = counts(c)
    return num(out.reshape((1, -1) if c.a.shape[0] == 1 else (-1, 1)))


@builtin("iscategorical", "tf = iscategorical(x)")
def _iscategorical(it, a, n):
    return np.array([[is_cat(a[0])]])


@builtin("isordinal", "tf = isordinal(c)")
def _isordinal(it, a, n):
    return np.array([[is_cat(a[0]) and a[0].ordinal]])


@builtin("isundefined", "tf = isundefined(c)")
def _isundefined(it, a, n):
    return ~np.isfinite(need(a[0], "isundefined").a)


@builtin("iscategory", "tf = iscategory(c, noms)")
def _iscategory(it, a, n):
    c = need(a[0], "iscategory")
    names = names_list(a[1], "iscategory")
    shape = a[1].a.shape if isinstance(a[1], Cell) else (1, 1)
    return np.array([x in c.cats for x in names]).reshape(shape, order="F")


@builtin("addcats", "c = addcats(c, noms)")
def _addcats(it, a, n):
    c, names = need(a[0], "addcats"), names_list(a[1], "addcats")
    already = [x for x in names if x in c.cats]
    if already:
        raise MError(f"addcats : la catégorie « {already[0]} » existe déjà.")
    return Categorical(c.a, c.cats + names, c.ordinal)


@builtin("removecats", "c = removecats(c) // removecats(c, noms)")
def _removecats(it, a, n):
    c = need(a[0], "removecats")
    if len(a) > 1:
        gone = set(names_list(a[1], "removecats"))
    else:
        gone = {name for name, total in zip(c.cats, counts(c)) if not total}
    return recode(c, [x for x in c.cats if x not in gone])


@builtin("renamecats", "c = renamecats(c, anciens, nouveaux) // renamecats(c, nouveaux)")
def _renamecats(it, a, n):
    c = need(a[0], "renamecats")
    old = names_list(a[1], "renamecats") if len(a) > 2 else list(c.cats)
    new = names_list(a[-1], "renamecats")
    if len(old) != len(new):
        raise MError("renamecats : autant de nouveaux noms que d'anciens.")
    missing = [x for x in old if x not in c.cats]
    if missing:
        raise MError(f"renamecats : la catégorie « {missing[0]} » n'existe pas.")
    change = dict(zip(old, new))
    cats = [change.get(x, x) for x in c.cats]
    if len(set(cats)) != len(cats):
        raise MError("renamecats : deux catégories auraient le même nom (utilisez mergecats).")
    return Categorical(c.a, cats, c.ordinal)


@builtin("reordercats", "c = reordercats(c) // reordercats(c, noms)")
def _reordercats(it, a, n):
    c = need(a[0], "reordercats")
    cats = names_list(a[1], "reordercats") if len(a) > 1 else sorted(c.cats)
    if sorted(cats) != sorted(c.cats):
        raise MError("reordercats : donnez chaque catégorie existante une fois et une seule.")
    return recode(c, cats)


@builtin("mergecats", "c = mergecats(c, anciens, nouveau)")
def _mergecats(it, a, n):
    c, old = need(a[0], "mergecats"), names_list(a[1], "mergecats")
    target = names_list(a[2], "mergecats")[0] if len(a) > 2 else old[0]
    missing = [x for x in old if x not in c.cats]
    if missing:
        raise MError(f"mergecats : la catégorie « {missing[0]} » n'existe pas.")
    names = [target if x in old else x for x in c.cats]
    keys = list(c.cats)
    items = raw_items(c)[0]
    return build(items, c.a.shape, keys, names, c.ordinal)


# ------------------------------------------------------------------ fonctions existantes
def wrap(names, make):
    """Ajoute le cas « categorical » à une fonction existante ; les autres arguments la laissent telle quelle."""
    for name in names:
        old = BUILTINS[name]

        def f(it, a, n, old=old, name=name):
            if not any(is_cat(v) for v in a):
                return old(it, a, n)
            return make(name, old, it, a, n)
        BUILTINS[name] = f


def present(c):
    """Catégories réellement utilisées, dans l'ordre de la liste."""
    return np.unique(c.a[np.isfinite(c.a)])


def unique(name, old, it, a, n):
    c = need(a[0], "unique")
    flat = c.a.flatten(order="F")
    values = present(c)
    if any(isinstance(v, Char) and v.text().lower() == "stable" for v in a[1:]):
        values = np.array(list(dict.fromkeys(flat[np.isfinite(flat)])))
    shape = (1, -1) if c.a.shape[0] == 1 else (-1, 1)
    result = c.new(values.reshape(shape))
    if n < 2:
        return result
    first = [int(np.flatnonzero(flat == v)[0]) + 1 for v in values]
    position = {v: k + 1 for k, v in enumerate(values)}
    where = [position.get(v, np.nan) for v in flat]
    return result, num(np.array(first, dtype=float).reshape(-1, 1)), num(np.array(where, dtype=float).reshape(-1, 1))


def equal(name, old, it, a, n):
    first = a[0]
    same = all(is_cat(v) and is_cat(first) and v.a.shape == first.a.shape and
               np.array_equal(v.texts(), first.texts()) for v in a[1:])
    return np.array([[bool(same)]])


def to_number(name, old, it, a, n):
    return old(it, [num(a[0].a + 1)] + list(a[1:]), n)


def member(name, old, it, a, n):
    model = a[0] if is_cat(a[0]) else a[1]
    left, shape = raw_items(a[0], "ismember")
    right = raw_items(a[1], "ismember")[0]
    found = np.array([x is not None and x in right for x in left]).reshape(shape, order="F")
    if n < 2:
        return found
    where = np.array([right.index(x) + 1 if x is not None and x in right else 0 for x in left], dtype=float)
    return found, num(where.reshape(shape, order="F"))


def ordered_only(name, old, it, a, n):
    c = a[0]
    if not c.ordinal:
        raise MError(f"{name} demande des catégories ordonnées : categorical(..., 'Ordinal', true).")
    values = c.a.reshape((-1, 1)) if 1 in c.a.shape else c.a
    out = old(it, [values] + list(a[1:]), 1)
    out = out[0] if isinstance(out, (list, tuple)) else out
    return c.new(out)


def refused(name, old, it, a, n):
    raise MError(f"{name} n'a pas de sens sur des catégories.")


def chart(name, old, it, a, n):
    """histogram(c) et pie(c) comptent les catégories ; bar(c, valeurs) les place sur l'axe."""
    if name in ("bar", "barh"):
        if len(a) < 2 or not is_cat(a[0]):
            raise MError(f"{name}(categories, valeurs) : les catégories en premier.")
        x = a[0]
        flat = x.a.flatten(order="F")
        if not np.all(np.isfinite(flat)):
            raise MError(f"{name} : une catégorie est <undefined>.")
        order = np.argsort(flat, kind="stable")
        values = numeric(a[1])
        values = values.reshape((-1, 1)) if 1 in values.shape else values
        if values.shape[0] != flat.size:
            raise MError(f"{name} : autant de valeurs que de catégories.")
        old(it, [num(values[order])] + list(a[2:]), 0)
        names = [x.cats[int(flat[k])] for k in order]
        ax = it.figures.axes()
    else:
        c = a[0]
        total = counts(c)
        if name == "pie":
            keep = total > 0
            return old(it, [num(total[keep].reshape(1, -1)), Cell(column_cell(c.cats).a[keep].T)], n)
        names = c.cats
        old_bar = BUILTINS["bar"]
        old_bar(it, [num(total.reshape(-1, 1))], 0)
        ax = it.figures.axes()
    positions = np.arange(1, len(names) + 1)
    if name == "barh":
        ax.set_yticks(positions, names)
    else:
        ax.set_xticks(positions, names)


wrap(("unique",), unique)
wrap(("isequal",), equal)
wrap(("double",), to_number)
wrap(("ismember",), member)
wrap(("min", "max"), ordered_only)
wrap(("mean", "median", "sum", "cumsum", "diff", "std", "abs", "round", "floor", "ceil", "fix"), refused)
wrap(("histogram", "pie", "bar", "barh"), chart)


def groups(name, old, it, a, n):
    c = need(a[0], "findgroups")
    values = present(c)
    ids = np.where(np.isfinite(c.a), np.searchsorted(values, c.a) + 1.0, np.nan)
    shape = (-1, 1) if c.a.shape[1] == 1 else (1, -1)
    return num(ids), c.new(values.reshape(shape))


wrap(("findgroups",), groups)
