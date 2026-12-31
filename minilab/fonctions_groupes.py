"""Résumés par groupe, jointures de tables, struct2table (1.3.7)."""
import numpy as np

from .analyse import MError
from .valeurs import Char, Cell, Struct, StructArray, TableObj, Func, num, numeric, temporel
from .fonctions import builtin
from .fonctions_tables import build, names_of, need_table, pick_rows, make_column, cell_column


def keys_of(col, name):
    """Une clé comparable par ligne : (manquante ?, valeur)."""
    if isinstance(col, Cell):
        if not all(isinstance(c, Char) for c in col.a.flat):
            raise MError(f"La colonne « {name} » ne peut pas servir à grouper (elle contient autre chose que du texte).")
        return [(0, c.text()) if c.a.size else (1, "") for c in col.a[:, 0]]
    if temporel(col):
        if col.kind == "calendarDuration":
            raise MError(f"La colonne « {name} » (durée calendaire) ne peut pas servir à grouper.")
        if col.kind == "categorical":
            return [(0, col.cats[int(c)]) if np.isfinite(c) else (1, "") for c in col.a[:, 0]]
    values = col.a if temporel(col) else col
    if values.shape[1] != 1:
        raise MError(f"La colonne « {name} » ne peut pas servir à grouper (plusieurs colonnes).")
    return [(1, 0.0) if np.isnan(v) else (0, float(np.real(v))) for v in values[:, 0]]


def order_of(t, name):
    """Comme keys_of, mais les catégories se rangent dans l'ordre de leur liste et non par ordre alphabétique."""
    col = t.cols[name]
    if getattr(col, "kind", None) == "categorical":
        return [(0, int(c)) if np.isfinite(c) else (1, 0) for c in col.a[:, 0]]
    return keys_of(col, name)


def columns_named(t, value, who):
    if isinstance(value, np.ndarray):
        wanted = [int(k) - 1 for k in value.flatten()]
        if any(k < 0 or k >= len(t.names) for k in wanted):
            raise MError(f"{who} : numéro de colonne hors de la table.")
        return [t.names[k] for k in wanted]
    names = names_of(value)
    for name in names:
        if name not in t.names:
            raise MError(f"{who} : la table n'a pas de colonne « {name} ».")
    return names


# ------------------------------------------------------------------ groupsummary
def spread(x, ddof_one):
    return 0.0 if x.size == 1 else float(np.var(x, ddof=ddof_one))


METHODS = {
    "sum": lambda x: x.sum(), "mean": np.mean, "median": np.median, "min": np.min, "max": np.max,
    "var": lambda x: spread(x, 1), "std": lambda x: np.sqrt(spread(x, 1)), "range": np.ptp,
    "nnz": lambda x: np.count_nonzero(x), "numunique": lambda x: np.unique(x).size,
    "mode": lambda x: np.unique(x)[np.argmax(np.unique(x, return_counts=True)[1])],
}
EMPTY = {"sum": 0.0, "nnz": 0.0, "numunique": 0.0}


@builtin("groupsummary", "G = groupsummary(T, colonnes) // groupsummary(T, colonnes, 'mean', donnees)")
def _groupsummary(it, a, n):
    if len(a) < 2:
        raise MError("groupsummary(T, colonnes, méthode, données) : au moins la table et les colonnes de groupe.")
    t = need_table(a[0], "groupsummary")
    groups = columns_named(t, a[1], "groupsummary")
    methods = []
    if len(a) > 2:
        given = list(a[2].a.flatten(order="F")) if isinstance(a[2], Cell) else [a[2]]
        for m in given:
            if isinstance(m, Func):
                methods.append(("fun", m))
                continue
            name = m.text().lower() if isinstance(m, Char) else ""
            if name == "all":
                methods += [(x, None) for x in ("mean", "sum", "min", "max", "median", "mode", "var", "std", "nnz")]
            elif name in METHODS:
                methods.append((name, None))
            else:
                raise MError(f"groupsummary : méthode « {name or '?'} » inconnue. Méthodes : {', '.join(METHODS)}, all.")
    if len(a) > 3:
        data = columns_named(t, a[3], "groupsummary")
    else:
        data = [x for x in t.names if x not in groups and isinstance(t.cols[x], np.ndarray)]
    if len(a) > 4:
        raise MError("groupsummary : les options supplémentaires ne sont pas prises en charge.")
    order = [order_of(t, g) for g in groups]
    rows = {}
    for i in range(t.nrows):
        rows.setdefault(tuple(column[i] for column in order), []).append(i)
    keys = sorted(rows)
    first = np.array([rows[k][0] for k in keys], dtype=int)
    names = list(groups) + ["GroupCount"]
    columns = [pick_rows(t.cols[g], first) for g in groups]
    columns.append(np.array([len(rows[k]) for k in keys], dtype=float).reshape(-1, 1))
    count_fun = 0
    for method, fun in methods:
        if fun is not None:
            count_fun += 1
        label = f"fun{count_fun}" if fun is not None else method
        for d in data:
            col = t.cols[d]
            if not isinstance(col, np.ndarray) or col.shape[1] != 1:
                raise MError(f"groupsummary : la colonne « {d} » n'est pas une colonne de nombres.")
            out = []
            for k in keys:
                x = col[rows[k], 0].astype(float)
                x = x[~np.isnan(x)]
                if fun is not None:
                    r = numeric(it.call(fun, [x.reshape(-1, 1)], 1)[0])
                    if r.size != 1:
                        raise MError("groupsummary : la fonction doit renvoyer une seule valeur par groupe.")
                    out.append(float(np.real(r.flat[0])))
                else:
                    out.append(float(METHODS[method](x)) if x.size else EMPTY.get(method, np.nan))
            names.append(f"{label}_{d}")
            columns.append(np.array(out, dtype=float).reshape(-1, 1))
    return build(names, columns)


# ------------------------------------------------------------------ jointures
def take(col, rows):
    """Lignes d'une colonne ; -1 donne une valeur manquante."""
    rows = np.asarray(rows, dtype=int)
    missing = rows < 0
    if not missing.any():
        return pick_rows(col, rows)
    safe = np.where(missing, 0, rows)
    if isinstance(col, Cell):
        out = np.empty((rows.size, 1), dtype=object)
        for i, r in enumerate(rows):
            out[i, 0] = Char.of("") if r < 0 else col.a[r, 0]
        return Cell(out)
    if temporel(col):
        if col.kind == "calendarDuration":
            raise MError("outerjoin : les durées calendaires manquantes ne sont pas prises en charge.")
        data = col.a[safe, :].copy() if col.a.shape[0] else np.zeros((rows.size, col.a.shape[1]))
        data[missing] = np.nan
        return col.new(data)
    out = col[safe, :].copy() if col.shape[0] else np.zeros((rows.size, col.shape[1]), dtype=col.dtype)
    if out.dtype == bool:
        out[missing] = False
    else:
        out = out.astype(complex if np.iscomplexobj(out) else float)
        out[missing] = np.nan
    return out


def join_options(a, who, extra=()):
    allowed = ("keys", "leftkeys", "rightkeys") + extra
    opts, rest = {}, list(a)
    while rest:
        name = rest[0].text().lower() if isinstance(rest[0], Char) else ""
        if name not in allowed or len(rest) < 2:
            raise MError(f"{who} : option non reconnue (options : {', '.join(allowed)}).")
        opts[name], rest = rest[1], rest[2:]
    return opts


def join_keys(left, right, opts, who):
    if "leftkeys" in opts or "rightkeys" in opts:
        if not ("leftkeys" in opts and "rightkeys" in opts):
            raise MError(f"{who} : donnez LeftKeys et RightKeys ensemble.")
        lk, rk = columns_named(left, opts["leftkeys"], who), columns_named(right, opts["rightkeys"], who)
    elif "keys" in opts:
        lk = rk = columns_named(left, opts["keys"], who)
        columns_named(right, opts["keys"], who)
    else:
        lk = rk = [x for x in left.names if x in right.names]
    if not lk or len(lk) != len(rk):
        raise MError(f"{who} : les deux tables n'ont pas de colonne commune (précisez 'Keys').")
    return lk, rk


def pairs_of(left, right, lk, rk):
    """Couples (ligne de gauche, ligne de droite) de mêmes clés ; une clé manquante ne correspond à rien."""
    def rows_keys(t, names):
        columns = [keys_of(t.cols[x], x) for x in names]
        return [tuple(c[i] for c in columns) for i in range(t.nrows)]
    lkeys, rkeys = rows_keys(left, lk), rows_keys(right, rk)
    where = {}
    for j, key in enumerate(rkeys):
        if not any(part[0] for part in key):
            where.setdefault(key, []).append(j)
    pairs = [(i, j) for i, key in enumerate(lkeys) for j in where.get(key, ())]
    if len(pairs) > 1_000_000:
        raise MError("Jointure trop grande (un million de lignes au maximum) : vérifiez les colonnes clés.")
    return pairs, lkeys, rkeys


def assemble(left, right, pairs, lkeys, rkeys, lk, rk, merge, both_keys):
    """Table résultat à partir des couples ; -1 marque une ligne sans correspondance."""
    pairs = sorted(pairs, key=lambda p: lkeys[p[0]] if p[0] >= 0 else rkeys[p[1]])
    li = [p[0] for p in pairs]
    ri = [p[1] for p in pairs]
    rnames = [x for x in right.names if both_keys or x not in rk]
    if merge:
        rnames = [x for x in rnames if x not in rk]      # la clé fusionnée garde son nom
    clash = set(left.names) & set(rnames)
    names, columns = [], []
    for x in left.names:
        col = take(left.cols[x], li)
        if merge and x in lk:
            other = right.cols[rk[lk.index(x)]]
            for row, (i, j) in enumerate(pairs):
                if i < 0:
                    target = col if isinstance(col, np.ndarray) else col.a
                    target[row, :] = other[j, :] if isinstance(other, np.ndarray) else other.a[j, :]
                    if getattr(col, "kind", None) == "categorical":
                        name = other.texts()[j, 0]
                        if name not in col.cats:
                            col.cats.append(name)
                        col.a[row, 0] = col.cats.index(name)
        names.append(x + "_L" if x in clash else x)
        columns.append(col)
    for x in rnames:
        names.append(x + "_R" if x in clash else x)
        columns.append(take(right.cols[x], ri))
    return build(names, columns)


def outputs(table, pairs, n):
    if n < 2:
        return table
    ia = num(np.array([p[0] + 1 for p in pairs], dtype=float).reshape(-1, 1))
    ib = num(np.array([p[1] + 1 for p in pairs], dtype=float).reshape(-1, 1))
    return table, ia, ib


@builtin("innerjoin", "T = innerjoin(Tgauche, Tdroite) // innerjoin(A, B, 'Keys', 'id')")
def _innerjoin(it, a, n):
    if len(a) < 2:
        raise MError("innerjoin attend deux tables.")
    left, right = need_table(a[0], "innerjoin"), need_table(a[1], "innerjoin")
    lk, rk = join_keys(left, right, join_options(a[2:], "innerjoin"), "innerjoin")
    pairs, lkeys, rkeys = pairs_of(left, right, lk, rk)
    pairs.sort(key=lambda p: lkeys[p[0]])
    return outputs(assemble(left, right, pairs, lkeys, rkeys, lk, rk, False, False), pairs, n)


@builtin("outerjoin", "T = outerjoin(A, B) // outerjoin(A, B, 'MergeKeys', true, 'Type', 'left')")
def _outerjoin(it, a, n):
    if len(a) < 2:
        raise MError("outerjoin attend deux tables.")
    left, right = need_table(a[0], "outerjoin"), need_table(a[1], "outerjoin")
    opts = join_options(a[2:], "outerjoin", ("type", "mergekeys"))
    lk, rk = join_keys(left, right, opts, "outerjoin")
    kind = opts["type"].text().lower() if "type" in opts else "full"
    if kind not in ("full", "left", "right"):
        raise MError("outerjoin : 'Type' vaut 'full', 'left' ou 'right'.")
    merge = bool(numeric(opts["mergekeys"]).flat[0]) if "mergekeys" in opts else False
    pairs, lkeys, rkeys = pairs_of(left, right, lk, rk)
    if kind != "right":
        matched = {p[0] for p in pairs}
        pairs += [(i, -1) for i in range(left.nrows) if i not in matched]
    if kind != "left":
        matched = {p[1] for p in pairs}
        pairs += [(-1, j) for j in range(right.nrows) if j not in matched]
    pairs.sort(key=lambda p: lkeys[p[0]] if p[0] >= 0 else rkeys[p[1]])
    return outputs(assemble(left, right, pairs, lkeys, rkeys, lk, rk, merge, True), pairs, n)


# ------------------------------------------------------------------ struct2table
@builtin("struct2table", "T = struct2table(S)")
def _struct2table(it, a, n):
    s = a[0]
    if isinstance(s, StructArray):
        items = list(s.a.flatten(order="F"))
        if not items:
            return TableObj()
        names = list(items[0].f)
        columns = []
        for name in names:
            values = [item.f[name] for item in items]
            if all(isinstance(v, np.ndarray) and v.shape == (1, 1) for v in values):
                columns.append(np.vstack(values))
            else:
                columns.append(cell_column(values))
        return build(names, columns)
    if isinstance(s, Struct):
        names = list(s.f)
        return build(names, [make_column(s.f[x], f"Le champ « {x} »") for x in names])
    raise MError("struct2table attend une structure ou un tableau de structures.")
