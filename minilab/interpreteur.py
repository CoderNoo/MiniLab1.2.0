"""Évaluation de l'arbre syntaxique."""
import difflib
import os
import sys
import numpy as np

from .analyse import MError, parse
from .valeurs import (Sym, Char, Cell, Struct, Func, MapObj, ParserObj, TableObj, num, numeric, size_of, truth, display, StructArray, is_int, cast_int, Integer,
                      text_of, class_of, StructArray, is_int, cast_int, temporel)
from .temps import Temporal
from . import confiance
from . import extensions, aide, fonctions, fonctions_plus, fonctions_extra, fonctions_ajout, fonctions_optim, fonctions_texte, fonctions_dates, fonctions_tables, fonctions_stats, fonctions_compat, fonctions_calcul, fonctions_interface, fonctions_signal, fonctions_temps, fonctions_fichiers, categoriel, fonctions_groupes, fonctions_tuiles  # noqa: F401  (le second ajoute des fonctions)


class Break(Exception):
    pass


class Continue(Exception):
    pass


class Return(Exception):
    pass


class TemporalRange(Exception):
    """Une borne de « a:b » est une date ou une durée."""


MAX_ELEMENTS = 20_000_000


def check_size(*dims):
    total = 1
    for d in dims:
        total *= max(int(d), 0)
    if total > MAX_ELEMENTS:
        raise MError(f"Tableau demandé trop grand ({total} éléments).")


class Scope:
    def __init__(self, nargin=0, nargout=0):
        self.vars, self.globals = {}, set()
        self.aliases, self.fname = {}, ""      # persistent : nom → clé ; nom de la fonction
        self.nargin, self.nargout = nargin, nargout


def friendly_error(name, exc, args=()):
    """Message clair pour une erreur interne de Python (le détail technique reste dans le rapport d'erreur)."""
    from . import seance
    seance.note(f"{name or 'opération'} : {type(exc).__name__} : {exc}")
    text = str(exc).lower()
    who = f"« {name} »" if name else "Cette opération"
    if "nan to integer" in text or "infinity to integer" in text:
        return f"{who} n'accepte pas NaN ni Inf pour cet argument."
    if "broadcast" in text or "must match exactly" in text or "shape mismatch" in text:
        return f"{who} : tailles incompatibles entre les arguments."
    if "zero-size" in text or "empty" in text or "must not be none" in text or "not enough values" in text:
        return f"{who} ne peut pas s'appliquer à un tableau vide ou incomplet."
    if "ufunc" in text or "must be real number" in text or "complex" in text:
        return f"{who} n'accepte pas les nombres complexes."
    kinds = ", ".join(dict.fromkeys(class_of(a) for a in args if hasattr(a, "__class__") and type(a) in
                                    (np.ndarray, Char, Cell, Struct, Func, StructArray, MapObj, Integer, TableObj, Temporal)))
    if isinstance(exc, (AttributeError, TypeError)) and kinds:
        return f"{who} n'accepte pas ces types d'arguments ({kinds}). Tapez help {name} pour voir l'usage." if name else \
            f"{who} n'est pas possible avec ces types de valeurs."
    from . import rapports                                  # cas non prévu : probablement un défaut de MiniLab
    rapports.capturer(exc, "fonction")
    if name:
        return f"{who} : arguments invalides. Tapez help {name} pour voir l'usage."
    return "Cette opération n'est pas possible avec ces valeurs."


class Interpreter:
    def __init__(self, write=None, read=None):
        self.write = write or (lambda s: print(s, end=""))
        self.read = read or (lambda prompt: input(prompt))
        self.base = Scope()
        self.scopes = [self.base]
        self.global_vars = {}
        self.local_functions = {}      # fonctions du fichier en cours
        self.debug = None              # débogueur actif (minilab.debogueur.Debugger)
        self.file_depth = 0            # >0 : on exécute le code d'un autre fichier que celui qui est déboggué
        self.loaded_functions = {}     # fonctions de fichiers déjà exécutés ou ouverts dans l'éditeur : appelables partout
        self.cwd = os.getcwd()
        self.long = "short"           # format d'affichage (format long, short e, bank…)
        self.compact = False
        self.stop = False
        self.figures = fonctions.Figures()
        self.builtins = fonctions.BUILTINS
        self.on_clc = lambda: None
        self.on_edit = lambda path: None
        self.on_doc = None             # ouvre la documentation de l'interface
        self.lang = "fr"
        self.exam = False             # mode examen : ni aide ni suggestions
        self.tic_time = None

    @property
    def scope(self):
        return self.scopes[-1]

    # ------------------------------------------------------------ entrée
    def run(self, source, filename=None):
        """Exécute du code.  Les erreurs sortent sous forme de MError."""
        self.stop = False
        if filename:
            self.filename = filename
        try:
            body, functions = parse(source)
            if filename and not confiance.autorise(source):     # les fonctions restent surveillées, même appelées plus tard
                for f in functions.values():
                    f["origine"] = (source, filename)
            if filename:
                self.local_functions = functions
                self.loaded_functions.update(functions)       # reste appelable depuis la fenêtre de commande
            else:
                self.local_functions.update(functions)
            if filename and functions and not body:
                first = next(iter(functions.values()))
                if first["params"]:
                    names = ", ".join(functions)
                    self.write(f"✔ Fonction(s) chargée(s) : {names}. Appelez-la depuis la fenêtre de commande, par ex. "
                               f"{first['name']}({', '.join(first['params'])}).\n")
                    return
                self.call_user(first, [], 0)
            elif filename:
                with confiance.execution(source, filename, self.read):
                    self.exec_block(body)
            else:
                self.exec_block(body)
        except Return:
            pass
        except (Break, Continue):
            raise MError("« break » et « continue » ne sont permis que dans une boucle.")
        except RecursionError:
            raise MError("Récursion trop profonde (la fonction s'appelle sans fin ?).")
        except MemoryError:
            raise MError("Mémoire insuffisante.")
        finally:
            del self.scopes[1:]

    def exec_block(self, body):
        for st in body:
            self.exec(st)

    def exec(self, st):
        if self.stop:
            raise KeyboardInterrupt
        kind, line = st[0], st[1]
        if self.debug is not None:
            self.debug.before(self, line)
        try:
            getattr(self, "st_" + kind)(*st[2:])
        except MError as e:
            if e.line is None:
                e.line = line
            elif e.pending:                      # ligne qui a appelé la fonction fautive
                e.calls.append((e.pending, line))
                e.pending = None
            raise
        except (Break, Continue, Return, RecursionError, MemoryError):
            raise
        except Exception as e:                      # erreurs numpy, etc.
            raise MError(friendly_error(None, e), line)

    # ------------------------------------------------------------ instructions
    def st_expr(self, e, show):
        name = e[1] if e[0] == "id" else None
        if e[0] == "id" and self.lookup(name) is None:
            values = self.call_name(name, [], 0)
        elif e[0] == "id":
            values = [self.lookup(name)]
        elif e[0] == "chain":
            values = self.eval_chain(e, 0)
        else:
            values = [self.eval(e)]
        if not values:
            return
        is_var = name is not None and self.lookup(name) is not None
        if not is_var:
            self.scope.vars["ans"] = values[0]
        if show:
            self.write(display(values[0], name if is_var else "ans", self.long, self.compact) + "\n")

    def st_assign(self, target, expr, show):
        value = self.eval(expr)
        self.assign(target, value)
        if show:
            self.show_var(target[0])

    def st_multi(self, targets, expr, show):
        n = len(targets)
        if expr[0] == "id" and self.lookup(expr[1]) is None:
            values = self.call_name(expr[1], [], n)
        elif expr[0] == "chain":
            values = self.eval_chain(expr, n)
        else:
            values = [self.eval(expr)]
        if len(values) < n:
            raise MError(f"Trop d'arguments de sortie : {n} demandés, {len(values)} disponibles.")
        for t, v in zip(targets, values):
            if t is not None:
                self.assign(t, v)
                if show:
                    self.show_var(t[0])

    def show_var(self, name):
        self.write(display(self.lookup(name), name, self.long, self.compact) + "\n")

    def st_if(self, branches, other):
        for cond, body in branches:
            if truth(self.eval(cond)):
                return self.exec_block(body)
        self.exec_block(other)

    def st_for(self, var, it, body):
        bounds = None
        if it[0] == "range":
            try:
                bounds = self.range_parts(it)
            except TemporalRange:
                pass
        if bounds:
            start, step, count = bounds
            items = (num(start + k * step) for k in range(count))
        else:
            v = self.eval(it)
            cols = size_of(v)[1] if size_of(v)[0] else 0
            items = (self.index(v, [("colon",), num(k + 1)]) for k in range(cols))
        for item in items:
            if self.stop:
                raise KeyboardInterrupt
            self.assign((var, []), item)
            try:
                self.exec_block(body)
            except Break:
                break
            except Continue:
                continue

    def st_while(self, cond, body):
        while truth(self.eval(cond)):
            if self.stop:
                raise KeyboardInterrupt
            try:
                self.exec_block(body)
            except Break:
                break
            except Continue:
                continue

    def st_switch(self, value, cases, other):
        v = self.eval(value)

        def same(c):
            if isinstance(c, Cell):
                return any(same(x) for x in c.a.flat)
            if isinstance(v, Char) or isinstance(c, Char):
                return isinstance(v, Char) and isinstance(c, Char) and v.text() == c.text()
            return numeric(c).size > 0 and numeric(v).size > 0 and numeric(v).flat[0] == numeric(c).flat[0]

        for case, body in cases:
            if same(self.eval(case)):
                return self.exec_block(body)
        self.exec_block(other)

    def st_try(self, body, ident, handler):
        depth = len(self.scopes)
        try:
            self.exec_block(body)
        except MError as e:
            del self.scopes[depth:]
            if ident:
                self.assign((ident, []), error_struct(e))
            self.exec_block(handler)

    def st_break(self):
        raise Break

    def st_continue(self):
        raise Continue

    def st_return(self):
        raise Return

    def st_global(self, names):
        for n in names:
            self.scope.globals.add(n)
            self.global_vars.setdefault(n, np.zeros((0, 0)))

    def st_persistent(self, names):
        owner = getattr(self.scope, "fname", "")
        for n in names:
            key = f"{owner}::{n}"
            self.scope.globals.add(n)
            self.scope.aliases[n] = key
            self.global_vars.setdefault(key, np.zeros((0, 0)))

    def st_command(self, name, args, show):
        values = self.call_name(name, [Char.of(a) for a in args], 0)
        if values and show:
            self.write(display(values[0], "ans", self.long, self.compact) + "\n")

    # ------------------------------------------------------------ variables
    def lookup(self, name):
        if name in self.scope.globals:
            return self.global_vars.get(self.scope.aliases.get(name, name))
        return self.scope.vars.get(name)

    def store(self, name, value):
        if name in self.scope.globals:
            self.global_vars[self.scope.aliases.get(name, name)] = value
        else:
            self.scope.vars[name] = value

    def assign(self, target, value):
        name, chain = target
        if not chain:
            self.store(name, value)
        elif len(chain) == 1 and chain[0][0] == "()" and self.assign_in_place(name, chain[0][1], value):
            return
        elif len(chain) == 1 and chain[0][0] == "{}" and self.append_cell(name, chain[0][1], value):
            return
        else:
            self.store(name, self.assign_into(self.lookup(name), chain, value))

    def assign_in_place(self, name, exprs, value):
        """A(i) = x ou A(i, j) = x sur un tableau de réels que personne d'autre ne détient : on écrit dans
        le tableau lui-même au lieu de le recopier (la copie rendait les boucles de remplissage quadratiques).
        Le comptage de références garantit qu'aucune autre variable, cellule ou fonction ne le voit."""
        if name in self.scope.globals or type(value) is not np.ndarray or value.shape != (1, 1) \
                or value.dtype != np.float64:
            return False
        cur = self.scope.vars.get(name)
        if type(cur) is not np.ndarray or cur.dtype != np.float64:
            return False
        exclusive = cur.base is None and sys.getrefcount(cur) == 3
        args = self.index_args(cur, exprs)
        if len(args) in (1, 2) and all(type(k) is np.ndarray and k.shape == (1, 1) and k.dtype == np.float64 for k in args):
            try:
                pos = [float(k[0, 0]) for k in args]
                if all(x == int(x) and x >= 1 for x in pos):
                    rows, cols = cur.shape
                    if exclusive and len(pos) == 1 and pos[0] <= cur.size:
                        n = int(pos[0]) - 1
                        cur[n % rows, n // rows] = value[0, 0]
                        return True
                    if exclusive and len(pos) == 2 and pos[0] <= rows and pos[1] <= cols:
                        cur[int(pos[0]) - 1, int(pos[1]) - 1] = value[0, 0]
                        return True
                    if len(pos) == 1 and pos[0] == cur.size + 1 and cur.ndim == 2:        # v(end+1) = x : nouveau tableau, l'ancien reste intact
                        if cur.size == 0 and cur.shape == (0, 0):
                            grown = np.empty((1, 1))
                        elif rows == 1 or cols == 1:
                            grown = np.empty((1, cur.size + 1) if rows == 1 else (cur.size + 1, 1))
                        else:
                            grown = None
                        if grown is not None:
                            flat = grown.reshape(-1)
                            flat[:cur.size] = cur.reshape(-1)
                            flat[cur.size] = value[0, 0]
                            self.store(name, grown)
                            return True
            except (TypeError, ValueError, IndexError):
                pass
        self.store(name, self.set_elements(cur, args, value))      # même chemin que l'affectation ordinaire
        return True

    def append_cell(self, name, exprs, value):
        """c{end+1} = x : construit directement le nouveau tableau de cellules (même résultat que le chemin ordinaire)."""
        if name in self.scope.globals or len(exprs) != 1:
            return False
        cur = self.scope.vars.get(name)
        if type(cur) is not Cell or cur.a.ndim != 2 or not (cur.a.shape[0] == 1 or cur.a.shape == (0, 0)):
            return False
        args = self.index_args(cur, exprs)
        k = args[0] if len(args) == 1 else None
        if type(k) is not np.ndarray or k.shape != (1, 1) or k.dtype != np.float64 or float(k[0, 0]) != cur.a.size + 1:
            return self._assign_cell_args(name, cur, args, value)
        grown = np.empty((1, cur.a.size + 1), dtype=object)
        grown[0, :cur.a.size] = cur.a[0] if cur.a.size else []
        grown[0, cur.a.size] = value
        self.store(name, Cell(grown))
        return True

    def _assign_cell_args(self, name, cur, args, value):
        box = np.empty((1, 1), dtype=object)
        box[0, 0] = value
        self.store(name, Cell(self.set_array(cur.a, args, box, lambda s: Cell.empty(*s).a)))
        return True

    def field_name(self, arg):
        return text_of(self.eval(arg[1]), "Le nom du champ") if isinstance(arg, tuple) else arg

    def assign_into(self, current, chain, value):
        (kind, arg), rest = chain[0], chain[1:]
        if kind == ".":
            arg = self.field_name(arg)
        if temporel(current) and kind == ".":
            from . import temps
            if rest:
                value = self.assign_into(temps.member(current, arg), rest, value)
            return temps.set_member(current, arg, value)
        if isinstance(current, TableObj):
            from .fonctions_tables import table_assign
            return table_assign(self, current, kind, arg, rest, value)
        if isinstance(current, ParserObj) and kind == "." and not rest:
            from .fonctions_optim import set_parser_property
            set_parser_property(current, arg, value)
            return current
        if isinstance(current, MapObj) and kind == "()":
            if len(arg) != 1:
                raise MError("Une Map s'indexe avec une seule clé : m(clé) = valeur.")
            key = current.key(self.eval(arg[0]))
            current.d[key] = self.assign_into(current.d.get(key), rest, value) if rest else value
            return current
        if kind == ".":
            if current is None or (isinstance(current, np.ndarray) and current.size == 0):
                current = Struct()
            if not isinstance(current, Struct):
                raise MError("Impossible d'ajouter un champ : la variable n'est pas une structure.")
            new = Struct(current.f)
            new.f[arg] = self.assign_into(new.f.get(arg), rest, value) if rest else value
            return new
        args = self.index_args(current, arg)
        if kind == "()" and (isinstance(value, Struct) or (rest and rest[0][0] == ".")) and \
                (current is None or isinstance(current, (Struct, StructArray))
                 or (isinstance(current, np.ndarray) and current.size == 0)):
            return self.assign_struct(current, args, rest, value)
        if rest:
            if kind == "{}":
                inner = None
                if isinstance(current, Cell):
                    try:
                        inner = self.index(current, args).a.flat[0]
                    except (MError, IndexError):
                        pass
                value = self.assign_into(inner, rest, value)
            else:
                raise MError("Affectation imbriquée non prise en charge ; passez par une variable intermédiaire.")
        if kind == "{}":
            if current is None or (isinstance(current, np.ndarray) and current.size == 0):
                current = Cell.empty()
            if not isinstance(current, Cell):
                raise MError("L'indexation {} est réservée aux tableaux de cellules.")
            box = np.empty((1, 1), dtype=object)
            box[0, 0] = value
            return Cell(self.set_array(current.a, args, box, lambda s: Cell.empty(*s).a))
        return self.set_elements(current, args, value)

    def assign_struct(self, current, args, rest, value):
        if isinstance(current, StructArray):
            array = current.a
        else:
            array = np.empty((1, 1 if isinstance(current, Struct) else 0), dtype=object)
            if isinstance(current, Struct):
                array[0, 0] = current
        if rest:
            try:
                found = self.index(StructArray(array), args)
            except (MError, IndexError):
                found = None
            value = self.assign_into(found if isinstance(found, Struct) else None, rest, value)
        box = np.empty((1, 1), dtype=object)
        box[0, 0] = value
        out = self.set_array(array, args, box, lambda s: np.empty(s, dtype=object)).copy()
        # tous les éléments ont les mêmes champs
        names = []
        for item in out.flat:
            names += [k for k in (item.f if item is not None else ()) if k not in names]
        for index in np.ndindex(out.shape):
            item = out[index]
            out[index] = Struct({k: item.f.get(k, np.zeros((0, 0))) if item is not None else np.zeros((0, 0))
                                 for k in names})
        return out[0, 0] if out.size == 1 else StructArray(out)

    def set_elements(self, current, args, value):
        # chemin rapide : un nombre réel placé à une position existante d'un tableau de réels
        if (type(current) is np.ndarray and type(value) is np.ndarray and current.dtype == np.float64
                and value.dtype == np.float64 and value.shape == (1, 1)):
            rows, cols = current.shape
            try:
                if len(args) == 1:
                    k = args[0]
                    if type(k) is np.ndarray and k.shape == (1, 1) and k.dtype == np.float64 and 1 <= k[0, 0] <= current.size \
                            and k[0, 0] == int(k[0, 0]):
                        n = int(k[0, 0]) - 1
                        out = current.copy()
                        out[n % rows, n // rows] = value[0, 0]
                        return out
                elif len(args) == 2:
                    i, j = args
                    if (type(i) is np.ndarray and type(j) is np.ndarray and i.shape == j.shape == (1, 1)
                            and i.dtype == j.dtype == np.float64 and 1 <= i[0, 0] <= rows and 1 <= j[0, 0] <= cols
                            and i[0, 0] == int(i[0, 0]) and j[0, 0] == int(j[0, 0])):
                        out = current.copy()
                        out[int(i[0, 0]) - 1, int(j[0, 0]) - 1] = value[0, 0]
                        return out
            except (TypeError, ValueError):
                pass
        if isinstance(current, StructArray) and isinstance(value, np.ndarray) and value.shape == (0, 0):
            return StructArray(self.delete(current.a, args))
        deleting = isinstance(value, np.ndarray) and value.shape == (0, 0)
        if temporel(current) or temporel(value):
            return self.set_temporal(current, args, value, deleting)
        if current is None:
            current = {Char: Char.of(""), Cell: Cell.empty()}.get(type(value), np.zeros((0, 0)))
        if isinstance(current, Cell):
            if deleting:
                return Cell(self.delete(current.a, args))
            if not isinstance(value, Cell):
                raise MError("Utilisez c{i} = valeur pour modifier le contenu d'une cellule.")
            return Cell(self.set_array(current.a, args, value.a, lambda s: Cell.empty(*s).a))
        if isinstance(current, (Struct, Func)) or isinstance(value, (Cell, Struct, Func)):
            raise MError("Types incompatibles pour cette affectation indexée.")
        base, new = numeric(current) if not isinstance(current, np.ndarray) else current, numeric(value)
        if deleting:
            out = self.delete(base, args)
            return Char(out) if isinstance(current, Char) else out
        chars = isinstance(value, Char) and (isinstance(current, Char) or base.size == 0)
        if is_int(base) or (base.size == 0 and is_int(new)):        # le type entier est conservé
            kind = base.dtype if is_int(base) else new.dtype
            out = self.set_array(np.asarray(base, dtype=kind), args, cast_int(new, kind),
                                 lambda s: np.zeros(s, dtype=kind))
            return out.view(Integer)
        if isinstance(value, np.ndarray) and value.dtype == bool and (base.dtype == bool or base.size == 0):
            dtype, new = bool, value
        elif np.iscomplexobj(new) or np.iscomplexobj(base):
            dtype = complex
        else:
            dtype = float
        out = self.set_array(base.astype(dtype, copy=False), args, new, lambda s: np.zeros(s, dtype=dtype))
        return Char(out) if chars else out

    def set_temporal(self, current, args, value, deleting):
        """t(i) = date : les cases ajoutées entre-temps sont NaT (ou une durée nulle)."""
        from . import temps
        if deleting:
            return current.new(self.delete(current.a, args))
        if "categorical" in (getattr(current, "kind", None), getattr(value, "kind", None)):
            from . import categoriel
            current, value = categoriel.prepare(current, value)
            return current.new(self.set_array(current.a, args, value.a, lambda s: np.full(s, np.nan)))
        if current is None or (isinstance(current, np.ndarray) and current.size == 0):
            current = value.new(np.zeros((0, 0), dtype=value.dtype))
        if not temporel(value):
            if current.kind == "datetime" and isinstance(value, (Char, Cell)):
                value = temps.as_datetime(value, current)
            elif current.kind == "duration" and isinstance(value, np.ndarray):
                value = temps.Duration(temps.days_of(value), current.fmt)
        if not temporel(value) or value.kind != current.kind:
            raise MError(f"Cette case attend une valeur {current.kind}.")
        if current.kind == "datetime":
            return current.new(self.set_array(current.a, args, value.a, lambda s: np.full(s, np.nan)))
        return current.new(self.set_array(current.a, args, value.a, lambda s: np.zeros(s, dtype=current.dtype)))

    def positions(self, idx, length, growing=False):
        """Convertit un indice MATLAB en positions numpy (base 0)."""
        if isinstance(idx, tuple):
            return np.arange(length)
        a = idx if isinstance(idx, np.ndarray) else numeric(idx)
        if a.dtype == bool:
            pos = np.flatnonzero(a.flatten(order="F"))
            if not growing and pos.size and pos[-1] >= length:
                raise MError("L'indice logique dépasse la taille du tableau.")
            return pos
        flat = np.real(a).flatten(order="F")
        if flat.size and (not np.all(np.isfinite(flat)) or np.any(flat != np.round(flat)) or np.any(flat < 1)):
            bad = flat[(flat < 1) | (flat != np.round(flat))]
            v = f"{bad[0]:g}" if bad.size else "NaN/Inf"
            raise MError(f"Indice invalide ({v}) : les indices sont des entiers à partir de 1.")
        pos = flat.astype(np.int64) - 1
        if not growing and pos.size and pos.max() >= length:
            raise MError(f"L'indice {pos.max() + 1} dépasse les limites du tableau (taille {length}).")
        return pos

    def set_array(self, base, args, new, blank):
        r, c = base.shape
        if len(args) == 1:
            pos = self.positions(args[0], base.size, growing=True)
            if new.size != 1 and new.size != pos.size:
                raise MError(f"Affectation impossible : {pos.size} éléments à gauche, {new.size} à droite.")
            need = int(pos.max()) + 1 if pos.size else 0
            if need > base.size:
                check_size(need)
                if base.size == 0:
                    shape = (need, 1) if new.shape[1] == 1 and new.shape[0] > 1 else (1, need)
                elif r == 1:
                    shape = (1, need)
                elif c == 1:
                    shape = (need, 1)
                else:
                    raise MError("Impossible d'agrandir une matrice avec un seul indice.")
                grown = blank(shape)
                grown.flat[:base.size] = base.flatten()
                base = grown
            else:
                base = base.copy()
            flat = base.reshape(-1, order="F")
            if new.size != 1:
                flat[pos] = new.flatten(order="F")
            elif flat.dtype == object:          # ne pas laisser numpy « déballer » le contenu
                for p in pos:
                    flat[p] = new.flat[0]
            else:
                flat[pos] = new.flat[0]
            return flat.reshape(base.shape, order="F")
        if len(args) != 2:
            raise MError("Seules les matrices à 1 ou 2 dimensions sont prises en charge.")
        rows = np.arange(new.shape[0]) if isinstance(args[0], tuple) and r == 0 else self.positions(args[0], r, True)
        cols = np.arange(new.shape[1]) if isinstance(args[1], tuple) and c == 0 else self.positions(args[1], c, True)
        if new.size != 1 and new.size != rows.size * cols.size:
            raise MError(f"Affectation impossible : zone de {rows.size}x{cols.size}, "
                         f"valeur de {new.shape[0]}x{new.shape[1]}.")
        nr = max(r, int(rows.max()) + 1 if rows.size else 0)
        nc = max(c, int(cols.max()) + 1 if cols.size else 0)
        check_size(nr, nc)
        out = blank((nr, nc))
        out[:r, :c] = base
        if new.size != 1:
            out[np.ix_(rows, cols)] = new.reshape((rows.size, cols.size), order="F")
        elif out.dtype == object:
            for i in rows:
                for j in cols:
                    out[i, j] = new.flat[0]
        else:
            out[np.ix_(rows, cols)] = new.flat[0]
        return out

    def delete(self, base, args):
        r, c = base.shape
        if len(args) == 1:
            pos = self.positions(args[0], base.size)
            keep = np.delete(base.flatten(order="F"), pos)
            return keep.reshape((-1, 1) if c == 1 and r > 1 else (1, -1))
        if len(args) == 2:
            rows, cols = self.positions(args[0], r), self.positions(args[1], c)
            if len(set(rows.tolist())) == r:
                return np.delete(base, cols, axis=1)
            if len(set(cols.tolist())) == c:
                return np.delete(base, rows, axis=0)
        raise MError("Pour supprimer, un seul indice doit désigner une partie des lignes ou colonnes.")

    def index(self, value, args):
        if isinstance(value, (Struct, Func)):
            if all(not isinstance(a, tuple) and numeric(a).size == 1 and numeric(a).flat[0] == 1 for a in args):
                return value
            raise MError("Cette valeur ne peut pas être indexée ainsi.")
        if isinstance(value, StructArray):
            picked = self.index(Cell(value.a), args).a
            return picked[0, 0] if picked.size == 1 else StructArray(picked)
        a = value if isinstance(value, np.ndarray) else value.a
        r, c = a.shape
        if len(args) == 0:
            out = a
        elif len(args) == 1:
            idx = args[0]
            pos = self.positions(idx, a.size)
            flat = a.flatten(order="F")[pos]
            if isinstance(idx, tuple):
                out = flat.reshape((-1, 1))
            else:
                shape = size_of(idx)
                is_bool = isinstance(idx, np.ndarray) and idx.dtype == bool
                if (r == 1 or c == 1) and (1 in shape or is_bool) and a.size:
                    out = flat.reshape((1, -1) if r == 1 else (-1, 1))
                elif is_bool:
                    out = flat.reshape((1, -1) if shape[0] == 1 else (-1, 1))
                else:
                    out = flat.reshape(shape, order="F")
        elif len(args) == 2 or all(isinstance(x, np.ndarray) and x.size == 1 and x.flat[0] == 1 for x in args[2:]):
            out = a[np.ix_(self.positions(args[0], r), self.positions(args[1], c))]
        else:
            raise MError("Seules les matrices à 1 ou 2 dimensions sont prises en charge.")
        if temporel(value):
            return value.new(out.copy())
        return type(value)(out) if isinstance(value, (Char, Cell)) else out.copy()

    def index_args(self, value, exprs):
        """Évalue les indices ; « end » vaut la taille de la dimension indexée."""
        out = []
        for k, e in enumerate(exprs):
            if e[0] == "colon":
                out.append(("colon",))
                continue
            shape = (0, 0) if value is None else size_of(value)
            self.end_stack.append(shape[0] * shape[1] if len(exprs) == 1 else shape[min(k, 1)])
            try:
                out.extend(self.eval_list(e))
            finally:
                self.end_stack.pop()
        return out

    end_stack = []

    # ------------------------------------------------------------ expressions
    def eval(self, e):
        k = e[0]
        if k == "num":
            return num(e[1])
        if k == "str":
            return Char.of(e[1])
        if k == "paren":
            return self.eval(e[1])
        if k == "id":
            v = self.lookup(e[1])
            if v is not None:
                return v
            return self.first(self.call_name(e[1], [], 1), e[1])
        if k == "chain":
            values = self.eval_chain(e, 1)
            return self.first(values, e[1][1] if e[1][0] == "id" else "expression")
        if k == "bin":
            op = e[1]
            if op in ("&&", "||"):
                def cond(x):
                    v = numeric(self.eval(x))
                    if v.size != 1:
                        raise MError(f"Les opérandes de « {op} » doivent être des scalaires.")
                    return bool(v.flat[0])
                left = cond(e[2])
                if (op == "&&" and not left) or (op == "||" and left):
                    return num(np.array(left))
                return num(np.array(cond(e[3])))
            return fonctions.binary(op, self.eval(e[2]), self.eval(e[3]))
        if k == "un":
            return fonctions.unary(e[1], self.eval(e[2]))
        if k == "range":
            try:
                start, step, count = self.range_parts(e)
            except TemporalRange:
                from . import temps
                return temps.colon(*[None if x is None else self.eval(x) for x in (e[1], e[2], e[3])])
            check_size(count)
            return (start + step * np.arange(count, dtype=float)).reshape((1, -1))
        if k == "matrix":
            return fonctions.concat([[v for x in row for v in self.eval_list(x)] for row in e[1]])
        if k == "cell":
            rows = []
            for row in e[1]:
                items = []
                for x in row:
                    for v in self.eval_list(x):
                        items.append(v)               # {1, {2}} : la cellule imbriquée reste une cellule
                rows.append(items)
            if not rows:
                return Cell.empty()
            if len({len(r) for r in rows}) > 1:
                raise MError("Les lignes du tableau de cellules n'ont pas la même longueur.")
            a = np.empty((len(rows), len(rows[0])), dtype=object)
            for i, r in enumerate(rows):
                for j, v in enumerate(r):
                    a[i, j] = v
            return Cell(a)
        if k == "end":
            return num(self.end_stack[-1])
        if k == "anon":
            captured = {}
            self.capture(e[2], set(e[1]), captured)
            func = Func(params=e[1], body=e[2], captured=captured)
            func.text = e[3]
            return func
        if k == "funchandle":
            return Func(name=e[1])
        raise MError("« : » n'est permis qu'à l'intérieur d'un indice.")

    def capture(self, node, params, out):
        if isinstance(node, tuple) and node[:1] == ("id",):
            v = self.lookup(node[1])
            if v is not None and node[1] not in params:
                out[node[1]] = v
        elif isinstance(node, (tuple, list)):
            for child in node:
                self.capture(child, params, out)

    def eval_list(self, e):
        """Comme eval, mais développe c{:} en plusieurs valeurs."""
        if e[0] == "chain" and e[2][-1][0] in ("{}", "."):
            return self.eval_chain(e, 1)
        return [self.eval(e)]

    def first(self, values, name):
        if not values:
            raise MError(f"« {name} » ne retourne aucune valeur.")
        return values[0]

    def range_parts(self, e):
        def part(x):
            value = self.eval(x)
            if temporel(value):
                raise TemporalRange()
            v = numeric(value)
            if v.size == 0:
                raise MError("Les bornes d'un intervalle ne peuvent pas être vides.")
            return float(np.real(v.flat[0]))
        start, stop = part(e[1]), part(e[3])
        step = 1.0 if e[2] is None else part(e[2])
        if not all(np.isfinite([start, step, stop])):
            raise MError("Les bornes d'un intervalle doivent être finies.")
        if step == 0 or (stop - start) / step < 0:
            return start, step, 0
        return start, step, int(np.floor((stop - start) / step + 1e-10)) + 1

    def eval_chain(self, e, nargout):
        base, chain = e[1], e[2]
        i = 0
        if base == ("id", "containers") and self.lookup("containers") is None and chain[0] == (".", "Map"):
            args = []
            if len(chain) > 1 and chain[1][0] == "()":
                args = [v for x in chain[1][1] for v in self.eval_list(x)]
                i = 1
            i += 1
            value = self.call_name("containers.Map", args, 1)[0]
            if i == len(chain):
                return [value]
        elif base[0] == "id" and self.lookup(base[1]) is None:
            args = []
            if chain[0][0] == "()":
                for x in chain[0][1]:
                    if x[0] in ("colon", "end"):
                        raise self.unknown(base[1])
                    args.extend(self.eval_list(x))
                i = 1
            if base[1] == "table":       # comme MATLAB, les colonnes prennent le nom des variables données
                self.input_names = [x[1] if x[0] == "id" else None for x in chain[0][1]] if i else []
            values = self.call_name(base[1], args, nargout if i == len(chain) else 1)
            if i == len(chain):
                return values
            value = self.first(values, base[1])
        else:
            value = self.eval(base)
        while i < len(chain):
            kind, arg = chain[i]
            last = i == len(chain) - 1
            if kind == ".":
                arg = self.field_name(arg)
            if isinstance(value, ParserObj) and kind == ".":
                from .fonctions_optim import PARSER_PROPS, PARSER_METHODS
                if arg in PARSER_PROPS:
                    value = PARSER_PROPS[arg](value)
                elif arg in PARSER_METHODS:
                    call_args = [value]
                    if i + 1 < len(chain) and chain[i + 1][0] == "()":
                        call_args += [v for x in chain[i + 1][1] for v in self.eval_list(x)]
                        i += 1
                    self.call_name(arg, call_args, 0)
                else:
                    raise MError(f"inputParser n'a pas de propriété « {arg} » (Results, Unmatched, UsingDefaults, FunctionName, KeepUnmatched, addRequired, addOptional, addParameter, parse).")
                i += 1
                continue
            if temporel(value) and kind == ".":
                from . import temps
                value = temps.member(value, arg)
                i += 1
                continue
            if isinstance(value, TableObj):
                from .fonctions_tables import table_member, table_index, table_brace
                if kind == ".":
                    value = table_member(value, arg)
                elif kind == "()":
                    value = table_index(self, value, self.index_args(value, arg))
                else:
                    value = table_brace(self, value, self.index_args(value, arg))
                i += 1
                continue
            if isinstance(value, MapObj):
                if kind == "()":
                    key = value.key(self.eval(arg[0])) if len(arg) == 1 else None
                    if key is None or key not in value.d:
                        raise MError(f"La clé « {text_of(self.eval(arg[0])) if arg and isinstance(self.eval(arg[0]), Char) else 'demandée'} » n'existe pas dans la Map.")
                    value = value.d[key]
                    i += 1
                    continue
                if kind == "." :
                    props = {"Count": lambda: num(float(len(value.d))), "KeyType": lambda: Char.of(value.key_type),
                             "ValueType": lambda: Char.of(value.value_type)}
                    if arg in props:
                        value = props[arg]()
                    elif arg in ("keys", "values", "isKey", "remove", "length"):
                        call_args = [value]
                        if i + 1 < len(chain) and chain[i + 1][0] == "()":
                            call_args += [v for x in chain[i + 1][1] for v in self.eval_list(x)]
                            i += 1
                        result = self.call_name("length" if arg == "length" else arg, call_args, 1)
                        value = self.first(result, arg) if result else value
                    else:
                        raise MError(f"La Map n'a pas de propriété « {arg} » (Count, KeyType, ValueType, keys, values, isKey, remove).")
                    i += 1
                    continue
            if kind == "." and isinstance(value, StructArray):
                found = []
                for item in value.a.flatten(order="F"):
                    if arg not in item.f:
                        raise MError(f"Champ « {arg} » inexistant.")
                    found.append(item.f[arg])
                if last:
                    return found
                raise MError("Choisissez un élément du tableau de structures, par exemple s(1).champ.")
            if kind == ".":
                if not isinstance(value, Struct):
                    raise MError("L'accès par « . » nécessite une structure.")
                if arg not in value.f:
                    raise MError(f"Champ « {arg} » inexistant.")
                value = value.f[arg]
            elif kind == "()" and isinstance(value, Func):
                args = [v for x in arg for v in self.eval_list(x)]
                values = self.call(value, args, nargout if last else 1)
                if last:
                    return values
                value = self.first(values, "fonction")
            elif kind == "()":
                value = self.index(value, self.index_args(value, arg))
            else:
                if not isinstance(value, Cell):
                    raise MError("L'indexation {} est réservée aux tableaux de cellules.")
                found = list(self.index(value, self.index_args(value, arg)).a.flatten(order="F"))
                if last:
                    return found
                if len(found) != 1:
                    raise MError("L'indexation {} doit désigner un seul élément ici.")
                value = found[0]
            i += 1
        return [value]

    # ------------------------------------------------------------ appels
    def find_function(self, name):
        if name in self.local_functions:
            return self.local_functions[name]
        if name in self.loaded_functions:
            return self.loaded_functions[name]
        for folder in [self.cwd] + getattr(self, "extra_paths", []):
            path = os.path.join(folder, name + ".m")
            if os.path.isfile(path):
                return path
        return None

    def call_name(self, name, args, nargout):
        found = self.find_function(name)
        if isinstance(found, dict):
            return self.call_user(found, args, nargout)
        if found:
            warned = getattr(self, "shadowed", set())
            if name in self.builtins and found not in warned:
                self.shadowed = warned | {found}
                self.write(f"Attention : le fichier « {name}.m » du dossier courant remplace la fonction {name}.\n")
            return self.call_file(name, found, args, nargout)
        ext = self.extension_pour(name, args)
        if ext:
            r = extensions.appeler(self, ext, name, args, nargout)
            return [] if r is None else [r]
        if name in self.builtins:
            try:
                result = self.builtins[name](self, args, nargout)
            except MError:
                raise
            except (KeyboardInterrupt, RecursionError, MemoryError, Break, Continue, Return):
                raise
            except IndexError:
                raise MError(f"Nombre d'arguments insuffisant ou invalide pour « {name} ».")
            except Exception as e:
                raise MError(friendly_error(name, e, args))
            if result is None:
                return []
            return list(result) if isinstance(result, (tuple, list)) else [result]
        manquante = None if self.exam else extensions.manquante(name)     # examen : aucun nom ni proposition
        if manquante:
            raise extensions.erreur_manquante(name, manquante)
        raise self.unknown(name)

    def extension_pour(self, name, args):
        """Extension qui doit traiter cet appel : une de ses nouvelles fonctions, ou une fonction de MiniLab appliquée à une expression symbolique."""
        ext = extensions.fournisseur(name)
        if ext:
            return ext
        if args and name in self.builtins and any(isinstance(a, Sym) for a in args) and extensions.surcharge(name):
            return "symbolique"
        return None

    def unknown(self, name):
        known = set(self.builtins) | set(self.scope.vars) | set(self.local_functions) | set(self.loaded_functions)
        try:
            known |= {f[:-2] for f in os.listdir(self.cwd) if f.endswith(".m")}
        except OSError:
            pass
        habits = {"print": ["fprintf", "disp"], "printf": ["fprintf"], "len": ["length"], "range": ["colon", "linspace"],
                  "average": ["mean"], "arcsin": ["asin"], "arccos": ["acos"], "arctan": ["atan"], "ln": ["log"]}
        close = [] if self.exam else (habits.get(name) or suggestions(name, known))
        msg = f"Fonction ou variable « {name} » non reconnue."
        if close:
            msg += " Vouliez-vous dire : " + ", ".join(close) + " ?"
        error = MError(msg)
        if close:
            error.fix = (name, close)
        return error

    def call_file(self, name, path, args, nargout):
        try:
            with open(path, "rb") as f:                 # un .m écrit par Matlab sous Windows peut être en cp1252 (accents des commentaires)
                raw = f.read()
            try:
                source = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                source = raw.decode("cp1252", errors="replace")
            source = source.replace("\r\n", "\n").replace("\r", "\n")
            body, functions = parse(source)
        except MError as e:
            e.file = e.file or name + ".m"
            raise
        saved = self.local_functions
        self.file_depth += 1
        guard = confiance.execution(source, path, self.read)
        guard.__enter__()
        try:
            if functions and not body:
                self.local_functions = functions
                return self.call_user(next(iter(functions.values())), args, nargout)
            if args:
                raise MError(f"« {name}.m » est un script : il n'accepte pas d'arguments.")
            self.local_functions = {**saved, **functions}
            try:
                self.exec_block(body)
            except Return:
                pass
            return []
        except MError as e:
            if not e.file:
                e.file, e.pending = name + ".m", e.pending or name
            raise
        finally:
            guard.__exit__(None, None, None)
            self.local_functions = saved
            self.file_depth -= 1

    def call_user(self, f, *args, **kwargs):
        if "origine" in f:
            with confiance.execution(*f["origine"], self.read):
                return self._call_user(f, *args, **kwargs)
        return self._call_user(f, *args, **kwargs)

    def _call_user(self, f, args, nargout):
        if len(args) > len(f["params"]) and "varargin" not in f["params"]:
            raise MError(f"Trop d'arguments d'entrée pour « {f['name']} ».")
        if nargout > max(len(f["outs"]), 0) and "varargout" not in f["outs"] and nargout > 1:
            raise MError(f"Trop d'arguments de sortie pour « {f['name']} ».")
        if len(self.scopes) > 500:
            raise MError("Récursion trop profonde (limite : 500 appels).")
        scope = Scope(len(args), nargout)
        scope.fname = f["name"]
        for k, p in enumerate(f["params"]):
            if p == "varargin" and k == len(f["params"]) - 1:
                rest = args[k:]
                cell = Cell.empty(1, len(rest))
                for j, v in enumerate(rest):
                    cell.a[0, j] = v
                scope.vars[p] = cell
            elif k < len(args):
                scope.vars[p] = args[k]
        self.scopes.append(scope)
        foreign = self.local_functions.get(f["name"]) is not f
        self.file_depth += foreign
        try:
            try:
                self.exec_block(f["body"])
            except Return:
                pass
            out = []
            names = list(f["outs"])
            if names and names[-1] == "varargout":
                extra = self.lookup("varargout")
                if extra is not None and not isinstance(extra, Cell):
                    raise MError("« varargout » doit être un tableau de cellules (varargout{1} = ...).")
                available = list(extra.a.flatten(order="F")) if extra is not None else []
                wanted = max(nargout, 1) - (len(names) - 1)
                if wanted > len(available) and nargout > len(names) - 1:
                    raise MError(f"« varargout » de « {f['name']} » ne contient que {len(available)} valeur(s) "
                                 f"pour {max(nargout, 1) - (len(names) - 1)} demandée(s).")
                names = names[:-1]
            else:
                available = []
            for k, name in enumerate(names[:max(nargout, 1)]):
                v = self.lookup(name)
                if v is None:
                    if k < max(nargout, 1) and (nargout > 0 or k > 0):
                        raise MError(f"La sortie « {name} » de « {f['name']} » n'a pas été définie.")
                    break
                out.append(v)
            out += available[:max(0, max(nargout, 1) - len(out))]
            return out
        except MError as e:
            e.pending = f["name"]
            raise
        finally:
            self.scopes.pop()
            self.file_depth -= foreign

    def call(self, func, args, nargout=1):
        """Appelle une valeur de type fonction."""
        if not isinstance(func, Func):
            name = text_of(func, "La fonction")
            return self.call_name(name, args, nargout)
        if func.name:
            return self.call_name(func.name, args, nargout)
        params = list(func.params)
        packed = None
        if params and params[-1] == "varargin":
            packed = Cell.empty(1, max(0, len(args) - len(params) + 1))
            for j, v in enumerate(args[len(params) - 1:]):
                packed.a[0, j] = v
            params = params[:-1]
        elif len(args) > len(params):
            raise MError("Trop d'arguments pour la fonction anonyme.")
        scope = Scope(len(args), nargout)
        scope.vars.update(func.captured)
        scope.vars.update(zip(params, args))
        if packed is not None:
            scope.vars["varargin"] = packed
        if len(self.scopes) > 500:
            raise MError("Récursion trop profonde.")
        self.scopes.append(scope)
        try:
            e = func.body
            if e[0] == "chain":
                return self.eval_chain(e, nargout)
            if e[0] == "id" and self.lookup(e[1]) is None:
                return self.call_name(e[1], [], nargout)
            return [self.eval(e)]
        finally:
            self.scopes.pop()


def error_struct(e):
    """L'objet d'erreur reçu par « catch err » (comme MException dans MATLAB)."""
    where = Struct({"file": Char.of(e.file or ""), "name": Char.of(e.pending or ""),
                    "line": num(float(e.line or 0))})
    return Struct({"message": Char.of(e.message), "identifier": Char.of(e.identifier), "stack": where})


def describe_function(func):
    if not isinstance(func, Func):
        raise MError("func2str attend une fonction (@...).")
    if func.name:
        return func.name
    return f"@({','.join(func.params)}) {getattr(func, 'text', '…')}"


def suggestions(word, names, n=3):
    """Noms dont l'orthographe se rapproche de « word »."""
    lower = {}
    for name in sorted(names):
        lower.setdefault(name.lower(), name)
    found = difflib.get_close_matches(word.lower(), list(lower), n=n * 2, cutoff=0.6)

    def score(c):
        ratio = difflib.SequenceMatcher(None, word.lower(), c).ratio()
        return (-(ratio + (0.15 if sorted(c) == sorted(word.lower()) else 0)), c)

    return [lower[c] for c in sorted(found, key=score)[:n]]
