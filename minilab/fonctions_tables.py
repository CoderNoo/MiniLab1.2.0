"""Tables (1.3.0) : table, array2table, table2array, readtable, writetable, sortrows, head, tail, summary, removevars, renamevars…
Une table range des colonnes nommées de même longueur : T.Age, T(2,:), T(T.Age > 20, :), T{1,2}, T.Age(3) = 9."""
import csv
import os
import re

import numpy as np

from .analyse import MError
from .protection import check_write
from .valeurs import Char, Cell, Struct, TableObj, num, numeric, size_of, display, temporel
from .fonctions import BUILTINS, builtin
from .fonctions_plus import bool_, cell_of
from .fonctions_extra import as_text


# ------------------------------------------------------------------ colonnes
def cell_column(items):
    a = np.empty((len(items), 1), dtype=object)
    for k, v in enumerate(items):
        a[k, 0] = v
    return Cell(a)


def make_column(v, what="La colonne"):
    """Met une valeur sous forme de colonne : vecteur ligne → colonne, texte → une case, liste de textes → colonne de textes."""
    if temporel(v):
        if min(v.a.shape) > 1:
            raise MError(f"{what} doit être un vecteur.")
        return v.new(v.a.reshape((-1, 1), order="F"))
    if isinstance(v, Char):
        return cell_column([v]) if v.a.size else cell_column([Char.of("")])
    if isinstance(v, Cell):
        if v.a.ndim != 2 or min(v.a.shape) > 1 and v.a.size:
            raise MError(f"{what} doit être une liste (une seule colonne ou une seule ligne), pas un tableau de cellules à deux dimensions.")
        return Cell(v.a.reshape((-1, 1), order="F"))
    if isinstance(v, np.ndarray):
        if v.ndim == 2 and v.shape[0] != 1 and v.shape[1] != 1 and v.size:
            raise MError(f"{what} doit être un vecteur. Pour transformer une matrice en table, utilisez array2table(A).")
        return v.reshape((-1, 1), order="F")
    raise MError(f"{what} doit contenir des nombres, des textes ou des booléens.")


def valid_name(text):
    name = re.sub(r"\W", "_", text.strip()) or "Var"
    return name if re.match(r"[A-Za-z_]", name) and not name[0].isdigit() else "x" + name


def names_of(v):
    if isinstance(v, Char):
        return [v.text()]
    if isinstance(v, Cell):
        return [c.text() for c in v.a.flatten(order="F")]
    raise MError("Les noms de variables doivent être du texte ou une liste de textes : {'Nom', 'Age'}.")


def build(names, columns):
    if len(set(names)) != len(names):
        raise MError("Deux colonnes portent le même nom : chaque colonne d'une table doit avoir un nom unique.")
    t = TableObj()
    for name, col in zip(names, columns):
        set_column(t, name, col, inplace=True)
    return t


def set_column(t, name, value, inplace=False):
    col = make_column(value)
    rows = size_of(col)[0]
    if t.names and rows != t.nrows and not (len(t.names) == 1 and name in t.names):
        raise MError(f"La colonne « {name} » a {rows} ligne(s) mais la table en a {t.nrows}.")
    out = t if inplace else t.copy()
    if name not in out.names:
        out.names.append(name)
    out.cols[name] = col
    return out


# ------------------------------------------------------------------ sélection
def pick_rows(col, pos):
    if temporel(col):
        return col.new(col.a[pos, :])
    return Cell(col.a[pos, :]) if isinstance(col, Cell) else col[pos, :]


def column_names(t, sel):
    if isinstance(sel, tuple):
        return list(t.names)
    if isinstance(sel, (Char, Cell)):
        out = names_of(sel)
        for n in out:
            if n not in t.names:
                raise MError(f"La table n'a pas de colonne « {n} » (colonnes : {', '.join(t.names)}).")
        return out
    pos = positions(sel, len(t.names))
    return [t.names[k] for k in pos]


def positions(idx, length):
    if isinstance(idx, tuple):
        return np.arange(length)
    a = idx if isinstance(idx, np.ndarray) else numeric(idx)
    if a.dtype == bool:
        if a.size > length:
            raise MError("L'indice logique dépasse la taille de la table.")
        return np.flatnonzero(a.flatten(order="F"))
    flat = np.real(a).flatten(order="F")
    if flat.size and (np.any(flat != np.round(flat)) or np.any(flat < 1)):
        raise MError("Les indices d'une table sont des entiers à partir de 1.")
    pos = flat.astype(np.int64) - 1
    if pos.size and pos.max() >= length:
        raise MError(f"L'indice {pos.max() + 1} dépasse la taille de la table ({length}).")
    return pos


def table_index(it, t, args):
    if len(args) != 2:
        raise MError("Une table s'indexe avec deux indices : T(lignes, colonnes), par exemple T(1:3, :) ou T(T.Age > 20, 'Nom').")
    rows = positions(args[0], t.nrows)
    names = column_names(t, args[1])
    return TableObj(names, {n: pick_rows(t.cols[n], rows) for n in names})


def table_brace(it, t, args):
    sub = table_index(it, t, args)
    cols = [sub.cols[n] for n in sub.names]
    if all(isinstance(c, np.ndarray) for c in cols):
        return np.hstack([c.astype(float) if c.dtype == bool else c for c in cols]) if len(cols) > 1 else cols[0]
    if len(cols) == 1 and sub.nrows == 1:
        return cols[0].a[0, 0]
    raise MError("T{i, j} donne le contenu d'une case : choisissez une seule ligne et une colonne de texte, ou seulement des colonnes numériques.")


def table_member(t, name):
    if name == "Properties":
        names = np.empty((1, len(t.names)), dtype=object)
        for k, n in enumerate(t.names):
            names[0, k] = Char.of(n)
        return Struct({"VariableNames": Cell(names), "NumRows": num(float(t.nrows)), "NumVariables": num(float(len(t.names)))})
    if name not in t.cols:
        raise MError(f"La table n'a pas de colonne « {name} » (colonnes : {', '.join(t.names) or 'aucune'}).")
    return t.cols[name]


def table_assign(it, t, kind, arg, rest, value):
    if kind == ".":
        if rest:
            if arg not in t.cols:
                raise MError(f"La table n'a pas de colonne « {arg} ».")
            value = it.assign_into(t.cols[arg], rest, value)
        return set_column(t, arg, value)
    if kind == "()" and not rest and isinstance(value, np.ndarray) and value.size == 0:
        args = it.index_args(t, arg)
        if len(args) == 2 and isinstance(args[1], tuple):
            drop = set(positions(args[0], t.nrows).tolist())
            keep = [k for k in range(t.nrows) if k not in drop]
            return TableObj(t.names, {n: pick_rows(t.cols[n], keep) for n in t.names})
        if len(args) == 2 and isinstance(args[0], tuple):
            gone = set(column_names(t, args[1]))
            names = [n for n in t.names if n not in gone]
            return TableObj(names, {n: t.cols[n] for n in names})
    raise MError("Pour modifier une table : T.colonne = valeurs, T.colonne(i) = x, ou T(lignes, :) = [] pour supprimer des lignes.")


# ------------------------------------------------------------------ fonctions
def split_options(a, allowed=("variablenames",)):
    """Sépare les valeurs des options 'VariableNames', {...} placées à la fin."""
    values, opts = list(a), {}
    while len(values) >= 2 and isinstance(values[-2], Char) and values[-2].text().lower() in allowed:
        opts[values[-2].text().lower()] = values[-1]
        values = values[:-2]
    return values, opts


@builtin("table", "T = table(col1, col2, ..., 'VariableNames', {'Nom', 'Age'})")
def _table(it, a, n):
    values, opts = split_options(a)
    given, it.input_names = getattr(it, "input_names", []), []
    if "variablenames" in opts:
        names = names_of(opts["variablenames"])
    else:
        names = [given[k] if k < len(given) and given[k] else f"Var{k + 1}" for k in range(len(values))]
    if len(names) != len(values):
        raise MError(f"table : {len(values)} colonne(s) mais {len(names)} nom(s) de variable.")
    return build(names, values)


@builtin("array2table", "T = array2table(A, 'VariableNames', {'a', 'b'})")
def _array2table(it, a, n):
    values, opts = split_options(a)
    A = numeric(values[0])
    if A.ndim != 2:
        raise MError("array2table attend une matrice à deux dimensions.")
    names = names_of(opts["variablenames"]) if "variablenames" in opts else [f"Var{k + 1}" for k in range(A.shape[1])]
    if len(names) != A.shape[1]:
        raise MError(f"array2table : la matrice a {A.shape[1]} colonne(s) mais {len(names)} nom(s) sont donnés.")
    return build(names, [A[:, k:k + 1] for k in range(A.shape[1])])


@builtin("table2array", "A = table2array(T)")
def _table2array(it, a, n):
    t = need_table(a[0], "table2array")
    cols = [t.cols[k] for k in t.names]
    if not all(isinstance(c, np.ndarray) for c in cols):
        raise MError("table2array : toutes les colonnes doivent être numériques (ici certaines contiennent du texte).")
    return np.hstack([c.astype(float) if c.dtype == bool else c for c in cols]) if cols else num(np.zeros((0, 0)))


def need_table(v, who):
    if not isinstance(v, TableObj):
        raise MError(f"{who} attend une table (créez-en une avec table(...) ou readtable('fichier.csv')).")
    return v


builtin("istable", "istable(x)")(lambda it, a, n: bool_(isinstance(a[0], TableObj)))
builtin("height", "h = height(T)")(lambda it, a, n: num(float(size_of(a[0])[0])))
builtin("width", "w = width(T)")(lambda it, a, n: num(float(size_of(a[0])[1])))

_sortrows_old = BUILTINS["sortrows"]


@builtin("sortrows", "B = sortrows(A, colonne) // T2 = sortrows(T, 'Age', 'descend')")
def _sortrows(it, a, n):
    if not a or not isinstance(a[0], TableObj):
        return _sortrows_old(it, a, n)
    t = a[0]
    keys = names_of(a[1]) if len(a) > 1 and isinstance(a[1], (Char, Cell)) else None
    if keys is None:
        keys = [t.names[k] for k in positions(a[1], len(t.names))] if len(a) > 1 else [t.names[0]]
    descend = len(a) > 2 and isinstance(a[2], Char) and a[2].text().lower().startswith("desc")
    order = np.arange(t.nrows)
    for key in reversed(keys):
        if key not in t.cols:
            raise MError(f"sortrows : la table n'a pas de colonne « {key} ».")
        col = t.cols[key]
        values = [c.text() for c in col.a.flatten(order="F")] if isinstance(col, Cell) else (col.a if temporel(col) else col).flatten(order="F")
        part = np.array([values[k] for k in order], dtype=object if isinstance(col, Cell) else float)
        idx = sorted(range(len(part)), key=lambda k: part[k], reverse=descend)      # tri stable
        order = order[idx]
    return TableObj(t.names, {k: pick_rows(t.cols[k], order) for k in t.names})


def head_tail(a, last, who):
    count = int(numeric(a[1]).flat[0]) if len(a) > 1 else 8
    t = a[0]
    r = size_of(t)[0]
    pos = np.arange(max(r - count, 0), r) if last else np.arange(min(count, r))
    if isinstance(t, TableObj):
        return TableObj(t.names, {k: pick_rows(t.cols[k], pos) for k in t.names})
    if isinstance(t, np.ndarray):
        return t[pos, :]
    raise MError(f"{who} attend une table ou une matrice.")


builtin("head", "T2 = head(T, k)  // les k premières lignes (8 par défaut)")(lambda it, a, n: head_tail(a, False, "head"))
builtin("tail", "T2 = tail(T, k)  // les k dernières lignes (8 par défaut)")(lambda it, a, n: head_tail(a, True, "tail"))


@builtin("summary", "summary(T)")
def _summary(it, a, n):
    t = need_table(a[0], "summary")
    it.write(f"Table de {t.nrows} ligne(s) et {len(t.names)} variable(s) :\n\n")
    for name in t.names:
        col = t.cols[name]
        if getattr(col, "kind", None) == "categorical":
            from . import categoriel
            it.write(f"    {name} : {t.nrows}×1 categorical\n")
            for label, total in zip(col.cats, categoriel.counts(col)):
                it.write(f"        {label}  {int(total)}\n")
            it.write("\n")
        elif temporel(col):
            it.write(f"    {name} : {t.nrows}×1 {col.kind}\n\n")
        elif isinstance(col, Cell):
            texts = [c.text() for c in col.a.flatten(order="F")]
            it.write(f"    {name} : {t.nrows}×1 texte, {len(set(texts))} valeur(s) différente(s)\n\n")
        else:
            v = col.astype(float).flatten()
            ok = v[~np.isnan(v)]
            it.write(f"    {name} : {t.nrows}×1 {'logical' if col.dtype == bool else 'double'}\n")
            if ok.size:
                it.write(f"        Minimum  {ok.min():g}\n        Médiane  {np.median(ok):g}\n        Maximum  {ok.max():g}\n")
            if ok.size < v.size:
                it.write(f"        Valeurs vides : {v.size - ok.size}\n")
            it.write("\n")
    return []


@builtin("removevars", "T2 = removevars(T, 'colonne' | {'a', 'b'})")
def _removevars(it, a, n):
    t = need_table(a[0], "removevars")
    gone = set(column_names(t, a[1]))
    names = [k for k in t.names if k not in gone]
    return TableObj(names, {k: t.cols[k] for k in names})


@builtin("renamevars", "T2 = renamevars(T, 'ancien', 'nouveau')")
def _renamevars(it, a, n):
    t = need_table(a[0], "renamevars")
    old, new = column_names(t, a[1]), names_of(a[2])
    if len(old) != len(new):
        raise MError("renamevars : autant de nouveaux noms que d'anciens noms.")
    mapping = dict(zip(old, new))
    names = [mapping.get(k, k) for k in t.names]
    if len(set(names)) != len(names):
        raise MError("renamevars : deux colonnes auraient le même nom.")
    return TableObj(names, {mapping.get(k, k): t.cols[k] for k in t.names})


# ------------------------------------------------------------------ fichiers CSV
def parse_number(text):
    try:
        return float(text)
    except ValueError:
        return None


@builtin("readtable", "T = readtable('fichier.csv')  // la première ligne donne les noms des colonnes")
def _readtable(it, a, n):
    path = os.path.join(it.cwd, as_text(a[0]))
    if not os.path.isfile(path):
        raise MError(f"readtable : le fichier « {as_text(a[0])} » est introuvable dans le dossier de travail.")
    if os.path.getsize(path) > 50_000_000:
        raise MError("readtable : fichier trop gros (plus de 50 Mo).")
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        text = f.read()
    first = text.split("\n", 1)[0]
    delimiter = max([",", ";", "\t"], key=first.count)
    rows = [r for r in csv.reader(text.splitlines(), delimiter=delimiter) if r]
    if not rows:
        return TableObj()
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    header = any(parse_number(x) is None and x.strip() for x in rows[0])
    names = [valid_name(x) for x in rows[0]] if header else [f"Var{k + 1}" for k in range(width)]
    data = rows[1:] if header else rows
    seen = {}
    for k, name in enumerate(names):
        seen[name] = seen.get(name, 0) + 1
        if seen[name] > 1:
            names[k] = f"{name}_{seen[name]}"
    cols = []
    for k in range(width):
        raw = [r[k].strip() for r in data]
        numbers = [parse_number(x) if x else float("nan") for x in raw]
        if all(v is not None for v in numbers):
            cols.append(np.array(numbers, dtype=float).reshape(-1, 1))
        else:
            cols.append(cell_column([Char.of(x) for x in raw]))
    return build(names, cols)


@builtin("writetable", "writetable(T, 'fichier.csv')")
def _writetable(it, a, n):
    t = need_table(a[0], "writetable")
    path = os.path.join(it.cwd, as_text(a[1]))
    if os.path.exists(path):
        answer = it.read(f"Le fichier « {as_text(a[1])} » existe : le remplacer ? (o/n) ")
        if str(answer).strip().lower() not in ("o", "oui", "y", "yes"):
            return []
    check_write(path)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(t.names)
        for i in range(t.nrows):
            w.writerow([c.a[i, 0].text() if isinstance(c, Cell) else (int(c[i, 0]) if c.dtype == bool else f"{c[i, 0]:.15g}") for c in (t.cols[k] for k in t.names)])
    return []
