"""Optimisation, options et fichiers (1.3.0) : optimset, optimget, odeset, fminunc, fsolve, lsqcurvefit,
linprog, sqrtm, logm, copyfile, movefile, rmdir. Uniquement des modules déjà livrés (numpy, scipy)."""
import os
import shutil

import numpy as np

from .analyse import MError
from .protection import check_write
from .valeurs import Char, Struct, num, numeric, scalar, text_of
from .fonctions import builtin
from .fonctions_plus import column, bool_, evaluator, path_of, vector


# ------------------------------------------------------------------ options
def make_options(name):
    def build(it, a, n):
        base = {}
        rest = list(a)
        if rest and isinstance(rest[0], Struct):
            base = dict(rest.pop(0).f)
        if len(rest) % 2:
            raise MError(f"{name} : écrivez des paires « 'Nom', valeur ».")
        for k in range(0, len(rest), 2):
            if not isinstance(rest[k], Char):
                raise MError(f"{name} : le nom d'une option est un texte, par exemple 'TolX'.")
            key = text_of(rest[k])
            existing = [x for x in base if x.lower() == key.lower()]
            base[existing[0] if existing else key] = rest[k + 1]
        return Struct(base)
    return build


builtin("optimset", "opts = optimset('TolX', 1e-8)")(make_options("optimset"))
builtin("odeset", "opts = odeset('RelTol', 1e-6)")(make_options("odeset"))


@builtin("optimget", "optimget(opts, 'TolX', defaut)")
def _optimget(it, a, n):
    if len(a) < 2 or not isinstance(a[0], Struct):
        raise MError("optimget(options, 'Nom') : le premier argument est une structure d'options.")
    key = text_of(a[1]).lower()
    for name, value in a[0].f.items():
        if name.lower() == key:
            return value
    if len(a) > 2:
        return a[2]
    return num(np.zeros((0, 0)))


def option(opts, key, default):
    if isinstance(opts, Struct):
        for name, value in opts.f.items():
            if name.lower() == key.lower():
                try:
                    return float(scalar(value))
                except Exception:
                    return default
    return default


def opts_of(a, k):
    return a[k] if len(a) > k and isinstance(a[k], Struct) else None


def objective(it, f, shape):
    return lambda v: float(f(v.reshape(shape)).flat[0].real)


def start_of(v, who):
    x0 = numeric(v).astype(float)
    if x0.size == 0 or not np.all(np.isfinite(x0)):
        raise MError(f"{who} : le point de départ doit contenir des nombres finis.")
    return x0


# ------------------------------------------------------------------ solveurs
@builtin("fminunc", "[x, fval, exitflag] = fminunc(f, x0)")
def _fminunc(it, a, n):
    from scipy.optimize import minimize
    if len(a) < 2:
        raise MError("fminunc(f, x0) : donnez la fonction et le point de départ.")
    f, x0, o = evaluator(it, a[0]), start_of(a[1], "fminunc"), opts_of(a, 2)
    r = minimize(objective(it, f, x0.shape), x0.flatten(), method="BFGS",
                 options={"gtol": option(o, "TolFun", 1e-6), "maxiter": int(option(o, "MaxIter", 400 * x0.size))})
    return num(r.x.reshape(x0.shape)), num(r.fun), num(1.0 if r.success or float(np.linalg.norm(r.jac)) < 1e-4 else 0.0)


@builtin("fsolve", "[x, fval, exitflag] = fsolve(f, x0)")
def _fsolve(it, a, n):
    from scipy.optimize import root
    if len(a) < 2:
        raise MError("fsolve(f, x0) : donnez la fonction et le point de départ.")
    f, x0, o = evaluator(it, a[0]), start_of(a[1], "fsolve"), opts_of(a, 2)

    def residual(v):
        return np.asarray(f(v.reshape(x0.shape)), dtype=float).flatten(order="F")
    r = root(residual, x0.flatten(), method="hybr", tol=option(o, "TolFun", 1e-10),
             options={"maxfev": int(option(o, "MaxFunEvals", 200 * (x0.size + 1)))})
    fx = residual(r.x)
    return num(r.x.reshape(x0.shape)), column(fx), num(1.0 if r.success else 0.0)


@builtin("lsqcurvefit", "[x, resnorm] = lsqcurvefit(f, x0, xdata, ydata)")
def _lsqcurvefit(it, a, n):
    from scipy.optimize import least_squares
    if len(a) < 4:
        raise MError("lsqcurvefit(f, x0, xdata, ydata) : il faut quatre arguments.")
    f, x0 = evaluator(it, a[0]), start_of(a[1], "lsqcurvefit")
    xdata, ydata = numeric(a[2]).astype(float), numeric(a[3]).astype(float)
    if xdata.size != ydata.size:
        raise MError("lsqcurvefit : xdata et ydata doivent avoir le même nombre d'éléments.")

    def residual(v):
        y = np.asarray(f(v.reshape(x0.shape), xdata), dtype=float)
        if y.size != ydata.size:
            raise MError("lsqcurvefit : f(x, xdata) doit retourner autant de valeurs que ydata.")
        return (y.reshape(ydata.shape) - ydata).flatten()
    r = least_squares(residual, x0.flatten(), method="lm" if x0.size <= ydata.size else "trf")
    return num(r.x.reshape(x0.shape)), num(float(np.sum(r.fun ** 2))), column(r.fun)


@builtin("linprog", "[x, fval, exitflag] = linprog(f, A, b, Aeq, beq, lb, ub)")
def _linprog(it, a, n):
    from scipy.optimize import linprog

    def get(k):
        if len(a) > k and numeric(a[k]).size:
            return numeric(a[k]).astype(float)
        return None
    c = vector(a[0]).astype(float) if a else None
    if c is None or c.size == 0:
        raise MError("linprog(f, A, b, Aeq, beq, lb, ub) : f est le vecteur des coûts.")
    A, b, Aeq, beq, lb, ub = (get(k) for k in range(1, 7))
    if (A is None) != (b is None) or (Aeq is None) != (beq is None):
        raise MError("linprog : A va avec b, Aeq va avec beq.")
    low = vector(a[5]).astype(float) if lb is not None else np.full(c.size, -np.inf)
    high = vector(a[6]).astype(float) if ub is not None else np.full(c.size, np.inf)
    r = linprog(c, A_ub=A, b_ub=None if b is None else b.flatten(), A_eq=Aeq,
                b_eq=None if beq is None else beq.flatten(), bounds=list(zip(low, high)), method="highs")
    flag = 1.0 if r.status == 0 else -2.0 if r.status == 2 else -3.0 if r.status == 3 else 0.0
    if r.x is None:
        return column(np.full(c.size, np.nan)), num(float("nan")), num(flag)
    return column(r.x), num(float(r.fun)), num(flag)


# ------------------------------------------------------------------ matrices
def square(m, who):
    m = numeric(m)
    if m.ndim != 2 or m.shape[0] != m.shape[1]:
        raise MError(f"{who} : la matrice doit être carrée.")
    return m


@builtin("sqrtm", "sqrtm(A)")
def _sqrtm(it, a, n):
    from scipy.linalg import sqrtm
    return num(sqrtm(square(a[0], "sqrtm")))


@builtin("logm", "logm(A)")
def _logm(it, a, n):
    from scipy.linalg import logm
    return num(logm(square(a[0], "logm")))


# ------------------------------------------------------------------ fichiers
def confirm(it, text):
    return str(it.read(text)).strip().lower() in ("o", "oui", "y", "yes")


@builtin("copyfile", "copyfile(source, destination)")
def _copyfile(it, a, n):
    if len(a) < 2:
        raise MError("copyfile(source, destination) : donnez les deux chemins.")
    src, dst = path_of(it, a[0]), path_of(it, a[1])
    if not os.path.exists(src):
        raise MError(f"Source introuvable : « {text_of(a[0])} ».")
    target = os.path.join(dst, os.path.basename(src)) if os.path.isdir(dst) else dst
    if os.path.exists(target) and not os.path.isdir(target) and not confirm(it, f"« {os.path.basename(target)} » existe déjà. Remplacer ? (o/n) "):
        it.write("Copie annulée.\n")
        return bool_(False)
    check_write(target)
    for racine, _, noms in os.walk(src):      # un dossier copié ne doit pas apporter de programme
        for nom in noms:
            check_write(os.path.join(target, os.path.relpath(racine, src), nom))
    try:
        shutil.copytree(src, target, dirs_exist_ok=True) if os.path.isdir(src) else shutil.copy2(src, target)
    except (OSError, shutil.Error) as e:
        raise MError(f"Copie impossible : {getattr(e, 'strerror', None) or e}")
    return bool_(True)


@builtin("movefile", "movefile(source, destination)")
def _movefile(it, a, n):
    if len(a) < 2:
        raise MError("movefile(source, destination) : donnez les deux chemins.")
    src, dst = path_of(it, a[0]), path_of(it, a[1])
    if not os.path.exists(src):
        raise MError(f"Source introuvable : « {text_of(a[0])} ».")
    target = os.path.join(dst, os.path.basename(src)) if os.path.isdir(dst) else dst
    if os.path.exists(target) and not confirm(it, f"« {os.path.basename(target)} » existe déjà. Remplacer ? (o/n) "):
        it.write("Déplacement annulé.\n")
        return bool_(False)
    check_write(target); check_write(src)
    try:
        if os.path.isfile(target):
            os.remove(target)
        shutil.move(src, target)
    except (OSError, shutil.Error) as e:
        raise MError(f"Déplacement impossible : {getattr(e, 'strerror', None) or e}")
    return bool_(True)


@builtin("rmdir", "rmdir(dossier)  /  rmdir(dossier, 's')")
def _rmdir(it, a, n):
    if not a:
        raise MError("rmdir(dossier) : donnez le dossier à supprimer.")
    path = path_of(it, a[0])
    if not os.path.isdir(path):
        raise MError(f"Dossier introuvable : « {text_of(a[0])} ».")
    check_write(path)
    recursive = len(a) > 1 and text_of(a[1]).lower() == "s"
    if os.path.dirname(path) == path or path == os.path.expanduser("~"):
        raise MError("rmdir : ce dossier est protégé.")
    if recursive and not confirm(it, f"Supprimer « {os.path.basename(path)} » et tout son contenu ? (o/n) "):
        it.write("Suppression annulée.\n")
        return bool_(False)
    try:
        shutil.rmtree(path) if recursive else os.rmdir(path)
    except OSError as e:
        raise MError(f"Suppression impossible : {e.strerror}")
    return bool_(True)


# ------------------------------------------------------------------ typecast, nargchk
INT_TYPES = {"int8": np.int8, "uint8": np.uint8, "int16": np.int16, "uint16": np.uint16, "int32": np.int32,
             "uint32": np.uint32, "int64": np.int64, "uint64": np.uint64, "single": np.float32, "double": np.float64}


@builtin("typecast", "y = typecast(x, 'uint8')")
def _typecast(it, a, n):
    from .valeurs import Integer, is_int
    if len(a) != 2 or not isinstance(a[1], Char):
        raise MError("typecast(x, 'type') : donnez un vecteur et le nom du type visé.")
    kind = text_of(a[1])
    if kind not in INT_TYPES:
        raise MError(f"typecast : type inconnu « {kind} ». Types : " + ", ".join(INT_TYPES) + ".")
    x = numeric(a[0])
    if x.ndim != 2 or min(x.shape) > 1 and x.size > 1:
        raise MError("typecast : x doit être un vecteur.")
    raw = np.asarray(x.flatten(order="F")).astype(x.dtype if is_int(x) else np.float64)
    target = INT_TYPES[kind]
    if raw.nbytes % np.dtype(target).itemsize:
        raise MError(f"typecast : {raw.nbytes} octets ne se découpent pas en « {kind} » ({np.dtype(target).itemsize} octets chacun).")
    out = np.frombuffer(raw.tobytes(), dtype=target).copy()
    if kind in ("single", "double"):
        out = out.astype(float)
    else:
        out = out.astype(target).view(Integer)
    return out.reshape((-1, 1)) if x.shape[1] == 1 and x.shape[0] > 1 else out.reshape((1, -1))


@builtin("nargchk", "msg = nargchk(minimum, maximum, n)")
def _nargchk(it, a, n):
    if len(a) < 3:
        raise MError("nargchk(minimum, maximum, n) : donnez les trois valeurs.")
    low, high, count = (float(scalar(v)) for v in a[:3])
    if count < low:
        return Char.of("Pas assez d'arguments d'entrée.")
    if count > high:
        return Char.of("Trop d'arguments d'entrée.")
    return Char.of("")


# ------------------------------------------------------------------ textscan
def scan_source(it, v):
    if isinstance(v, Char):
        return text_of(v)
    from .fonctions_extra import get_file
    return get_file(it, v).read()


@builtin("textscan", "C = textscan(texte ou fid, '%s %f', 'Delimiter', ',', 'HeaderLines', 1)")
def _textscan(it, a, n):
    from .valeurs import Cell
    from .fonctions_plus import cell_of
    if len(a) < 2 or not isinstance(a[1], Char):
        raise MError("textscan(source, format) : la source est un texte ou un fid ; le format ressemble à '%s %f'.")
    import re
    specs = re.findall(r"%(\*?)(\d*)(?:\.\d+)?([a-zA-Z]+)", text_of(a[1]))
    if not specs or any(k not in ("f", "n", "d", "u", "s", "q", "d8", "d16", "d32", "d64", "u8", "u16", "u32", "u64") for _, _, k in specs):
        raise MError("textscan : formats acceptés : %f %n %d %u %s %q ; %*s ignore une colonne.")
    delimiter, header = None, 0
    rest = list(a[2:])
    for k in range(0, len(rest) - 1, 2):
        key = text_of(rest[k]).lower() if isinstance(rest[k], Char) else ""
        if key == "delimiter":
            delimiter = text_of(rest[k + 1]).replace("\\t", "\t")
        elif key == "headerlines":
            header = int(scalar(rest[k + 1]))
        elif key not in ("collectoutput", "emptyvalue", "treatasempty", "commentstyle", "endofline"):
            raise MError(f"textscan : option inconnue « {text_of(rest[k])} » (Delimiter, HeaderLines).")
    text = scan_source(it, a[0])
    if len(text) > 5_000_000:
        raise MError("textscan : texte trop gros (plus de 5 Mo).")
    lines = text.splitlines()[max(header, 0):]
    tokens = []
    for line in lines:
        if not line.strip():
            continue
        parts = [t.strip() for t in line.split(delimiter)] if delimiter else line.split()
        tokens.extend(parts)
    keep = [s for s in specs if not s[0]]
    columns = [[] for _ in keep]
    for k, tok in enumerate(tokens):
        star, _, kind = specs[k % len(specs)]
        if star:
            continue
        slot = sum(1 for s in specs[:k % len(specs)] if not s[0])
        if kind in ("s", "q"):
            columns[slot].append(Char.of(tok.strip('"') if kind == "q" else tok))
        else:
            try:
                columns[slot].append(float(tok.replace(",", ".") if delimiter == ";" else tok))
            except ValueError:
                columns[slot].append(float("nan"))
    out = []
    for (star, _, kind), col in zip(keep, columns):
        if kind in ("s", "q"):
            arr = np.empty((len(col), 1), dtype=object)
            for k, v in enumerate(col):
                arr[k, 0] = v
            out.append(Cell(arr))
        else:
            out.append(column(col))
    return cell_of(out)


# ------------------------------------------------------------------ inputParser
def valid(it, check, value):
    if check is None:
        return True
    try:
        r = it.call(check, [value], 1)
    except MError:
        return False
    return bool(r) and bool(np.all(numeric(r[0]) != 0)) if r else True


def pick_name(parser, name, names):
    key = text_of(name)
    for candidate in names:
        if (candidate == key) if parser.case_sensitive else (candidate.lower() == key.lower()):
            return candidate
    return None


@builtin("inputParser", "p = inputParser")
def _inputparser(it, a, n):
    from .valeurs import ParserObj
    return ParserObj()


def parser_of(a, who):
    from .valeurs import ParserObj
    if not a or not isinstance(a[0], ParserObj):
        raise MError(f"{who}(p, …) : le premier argument est un inputParser (p = inputParser).")
    return a[0]


def declared(p, name, who):
    taken = [n for n, _ in p.required] + [n for n, _, _ in p.optional] + list(p.params)
    if not isinstance(name, Char) or not text_of(name).isidentifier():
        raise MError(f"{who} : le nom doit être un texte valide, par exemple 'taille'.")
    if text_of(name) in taken:
        raise MError(f"{who} : « {text_of(name)} » est déjà déclaré.")
    return text_of(name)


@builtin("addRequired", "addRequired(p, 'nom', validateur)")
def _add_required(it, a, n):
    p = parser_of(a, "addRequired")
    if len(a) < 2:
        raise MError("addRequired(p, 'nom') : donnez le nom du paramètre.")
    if p.optional or p.params:
        raise MError("addRequired : déclarez les paramètres obligatoires avant les autres.")
    p.required.append((declared(p, a[1], "addRequired"), a[2] if len(a) > 2 else None))


@builtin("addOptional", "addOptional(p, 'nom', défaut, validateur)")
def _add_optional(it, a, n):
    p = parser_of(a, "addOptional")
    if len(a) < 3:
        raise MError("addOptional(p, 'nom', défaut) : donnez le nom et la valeur par défaut.")
    if p.params:
        raise MError("addOptional : déclarez les paramètres optionnels avant les paires nom-valeur.")
    p.optional.append((declared(p, a[1], "addOptional"), a[2], a[3] if len(a) > 3 else None))


def add_parameter(it, a, n):
    p = parser_of(a, "addParameter")
    if len(a) < 3:
        raise MError("addParameter(p, 'nom', défaut) : donnez le nom et la valeur par défaut.")
    p.params[declared(p, a[1], "addParameter")] = (a[2], a[3] if len(a) > 3 else None)


builtin("addParameter", "addParameter(p, 'nom', défaut, validateur)")(add_parameter)
builtin("addParamValue", "addParamValue(p, 'nom', défaut, validateur)")(add_parameter)


@builtin("parse", "parse(p, arg1, arg2, …)")
def _parse(it, a, n):
    p = parser_of(a, "parse")
    args = list(a[1:])
    who = p.function_name or "inputParser"
    if len(args) < len(p.required):
        raise MError(f"{who} : pas assez d'arguments (il en faut au moins {len(p.required)} : "
                     + ", ".join(name for name, _ in p.required) + ").")
    results, k = {}, 0
    for name, check in p.required:
        if not valid(it, check, args[k]):
            raise MError(f"{who} : la valeur de « {name} » est invalide.")
        results[name] = args[k]
        k += 1
    defaults = []
    for name, default, check in p.optional:
        takes = k < len(args) and not (isinstance(args[k], Char) and pick_name(p, args[k], p.params) is not None) \
            and valid(it, check, args[k])
        if takes:
            results[name] = args[k]
            k += 1
        else:
            results[name] = default
            defaults.append(name)
    if (len(args) - k) % 2:
        raise MError(f"{who} : après les arguments positionnels, écrivez des paires 'nom', valeur.")
    given, unmatched = set(), {}
    while k < len(args):
        key, value = args[k], args[k + 1]
        match = pick_name(p, key, p.params) if isinstance(key, Char) else None
        if match is None:
            if not p.keep_unmatched:
                label = text_of(key) if isinstance(key, Char) else "?"
                raise MError(f"{who} : paramètre inconnu « {label} ». Paramètres connus : " + (", ".join(p.params) or "aucun") + ".")
            unmatched[text_of(key)] = value
        else:
            if not valid(it, p.params[match][1], value):
                raise MError(f"{who} : la valeur de « {match} » est invalide.")
            results[match] = value
            given.add(match)
        k += 2
    for name, (default, _) in p.params.items():
        if name not in given:
            results[name] = default
            defaults.append(name)
    order = [x for x, _ in p.required] + [x for x, _, _ in p.optional] + list(p.params)
    p.results = Struct({name: results[name] for name in sorted(order, key=str.lower)})
    p.unmatched, p.defaults = Struct(unmatched), defaults


def set_parser_property(p, name, value):
    flags = {"KeepUnmatched": "keep_unmatched", "CaseSensitive": "case_sensitive"}
    if name == "FunctionName":
        p.function_name = text_of(value)
    elif name in flags:
        setattr(p, flags[name], bool(np.all(numeric(value) != 0)))
    else:
        raise MError(f"inputParser : « {name} » ne se modifie pas (FunctionName, KeepUnmatched, CaseSensitive).")


def _defaults_cell(p):
    from .fonctions_plus import cell_of
    return cell_of([Char.of(x) for x in p.defaults])


PARSER_PROPS = {"Results": lambda p: p.results, "Unmatched": lambda p: p.unmatched, "UsingDefaults": _defaults_cell,
                "FunctionName": lambda p: Char.of(p.function_name), "KeepUnmatched": lambda p: bool_(p.keep_unmatched),
                "CaseSensitive": lambda p: bool_(p.case_sensitive)}
PARSER_METHODS = ("addRequired", "addOptional", "addParameter", "addParamValue", "parse")
