"""Fonctions MATLAB complémentaires (1.2.7) : langage, fichiers, statistiques, graphiques et dates.
Uniquement des modules déjà livrés avec les installateurs."""
import datetime
import math
import os
import re
import time

import numpy as np

from . import pdf
from .analyse import MError
from .protection import check_write
from .valeurs import (Char, Cell, Struct, Func, MapObj, num, numeric, size_of, scalar, integer, text_of, display, is_int)
from .fonctions import BUILTINS, builtin, format_text, unescape
from .fonctions_plus import column, row, bool_, cell_of


def as_text(v, what="L'argument"):
    return text_of(v, what)


# ================================================================ langage
def function_arity(it, name, which):
    found = it.find_function(name)
    if found is None:
        raise MError(f"« {name} » n'est pas une fonction utilisateur.")
    if isinstance(found, str):
        from .analyse import parse
        body, functions = parse(open(found, encoding="utf-8-sig", errors="replace").read())
        found = next(iter(functions.values())) if functions else None
        if found is None:
            raise MError(f"« {name} » est un script, pas une fonction.")
    names = found["params" if which == "in" else "outs"]
    variable = names and names[-1] == ("varargin" if which == "in" else "varargout")
    return -len(names) if variable else len(names)


@builtin("nargin", "nargin // nargin('fonction')")
def _nargin(it, a, n):
    return num(it.scope.nargin) if not a else num(function_arity(it, as_text(a[0]), "in"))


@builtin("nargout", "nargout // nargout('fonction')")
def _nargout(it, a, n):
    return num(it.scope.nargout) if not a else num(function_arity(it, as_text(a[0]), "out"))


@builtin("narginchk", "narginchk(minimum, maximum)")
def _narginchk(it, a, n):
    low, high = scalar(a[0]), scalar(a[1])
    if it.scope.nargin < low:
        raise MError("Pas assez d'arguments d'entrée.")
    if it.scope.nargin > high:
        raise MError("Trop d'arguments d'entrée.")


@builtin("nargoutchk", "nargoutchk(minimum, maximum)")
def _nargoutchk(it, a, n):
    low, high = scalar(a[0]), scalar(a[1])
    if it.scope.nargout < low:
        raise MError("Pas assez d'arguments de sortie.")
    if it.scope.nargout > high:
        raise MError("Trop d'arguments de sortie.")


def run_text(it, code):
    from .analyse import parse
    body, functions = parse(code)
    it.local_functions.update(functions)
    it.exec_block(body)


@builtin("eval", "eval(code) // eval(code, codeSiErreur)")
def _eval(it, a, n):
    try:
        run_text(it, as_text(a[0], "Le code"))
    except MError:
        if len(a) < 2:
            raise
        run_text(it, as_text(a[1], "Le code"))


@builtin("evalc", "texte = evalc(code)")
def _evalc(it, a, n):
    out, saved = [], it.write
    it.write = out.append
    try:
        run_text(it, as_text(a[0], "Le code"))
    finally:
        it.write = saved
    return Char.of("".join(out))


@builtin("evalin", "evalin('base', code)")
def _evalin(it, a, n):
    where = as_text(a[0])
    if where not in ("base", "caller"):
        raise MError("evalin : le contexte doit être 'base' ou 'caller'.")
    scopes, target = it.scopes, it.base if where == "base" else it.scopes[max(0, len(it.scopes) - 2)]
    it.scopes = scopes + [target]
    try:
        run_text(it, as_text(a[1], "Le code"))
    finally:
        it.scopes = scopes


@builtin("assignin", "assignin('base', 'nom', valeur)")
def _assignin(it, a, n):
    where = as_text(a[0])
    if where not in ("base", "caller"):
        raise MError("assignin : le contexte doit être 'base' ou 'caller'.")
    target = it.base if where == "base" else it.scopes[max(0, len(it.scopes) - 2)]
    target.vars[as_text(a[1])] = a[2]


@builtin("mfilename", "nom = mfilename")
def _mfilename(it, a, n):
    return Char.of(os.path.splitext(getattr(it, "filename", "") or "")[0])


@builtin("exit", "exit")
def _exit(it, a, n):
    it.write("Pour quitter MiniLab, fermez la fenêtre.\n")


BUILTINS["quit"] = BUILTINS["exit"]


@builtin("drawnow", "drawnow")
def _drawnow(it, a, n):
    return None


@builtin("beep", "beep")
def _beep(it, a, n):
    return None


@builtin("print_usage", "print_usage")
def _print_usage(it, a, n):
    raise MError("Utilisation incorrecte de la fonction.")


@builtin("assert", "assert(condition) // assert(condition, 'message')")
def _assert(it, a, n):
    if len(a) >= 2 and isinstance(a[1], Char):
        ok = bool(np.all(numeric(a[0]) != 0)) if numeric(a[0]).size else False
        if not ok:
            raise MError(format_text(as_text(a[1]), a[2:]))
        return
    if len(a) == 2:                          # assert(valeur, attendu)
        if not (numeric(a[0]).shape == numeric(a[1]).shape and np.all(numeric(a[0]) == numeric(a[1]))):
            raise MError("Assertion échouée : les valeurs diffèrent.")
        return
    if not (numeric(a[0]).size and np.all(numeric(a[0]) != 0)):
        raise MError("Assertion échouée.")


@builtin("MException", "ME = MException('id:cas', 'message %d', valeurs)")
def _mexception(it, a, n):
    from .interpreteur import Struct as _S
    identifier, text = as_text(a[0]), format_text(as_text(a[1]), a[2:])
    return Struct({"message": Char.of(text), "identifier": Char.of(identifier),
                   "stack": Struct({"file": Char.of(""), "name": Char.of(""), "line": num(0.0)})})


def raise_struct(v):
    e = MError(text_of(v.f["message"]))
    e.identifier = text_of(v.f["identifier"]) if "identifier" in v.f else ""
    raise e


@builtin("rethrow", "rethrow(ME)")
def _rethrow(it, a, n):
    if not isinstance(a[0], Struct) or "message" not in a[0].f:
        raise MError("rethrow attend un objet d'erreur (ME).")
    raise_struct(a[0])


BUILTINS["throw"] = BUILTINS["rethrow"]
BUILTINS["throwAsCaller"] = BUILTINS["rethrow"]


@builtin("getReport", "texte = getReport(ME)")
def _getreport(it, a, n):
    return Char.of("Erreur : " + text_of(a[0].f["message"]))


_old_error = BUILTINS["error"]


@builtin("error", "error('message %d', x) // error('id:cas', 'message') // error(ME)")
def _error(it, a, n):
    if a and isinstance(a[0], Struct) and "message" in a[0].f:
        raise_struct(a[0])
    return _old_error(it, a, n)


@builtin("validateattributes", "validateattributes(x, {'numeric'}, {'positive', 'scalar'})")
def _validateattributes(it, a, n):
    from .valeurs import class_of
    classes = [text_of(c) for c in a[1].a.flat] if isinstance(a[1], Cell) else []
    cls = class_of(a[0])
    numeric_ok = "numeric" in classes and cls in ("double", "single") or cls.startswith(("int", "uint"))
    if classes and cls not in classes and not numeric_ok:
        raise MError(f"La valeur doit être de type {', '.join(classes)} (reçu : {cls}).")
    x = numeric(a[0]) if cls != "char" else np.zeros(0)
    for attr in (text_of(c) for c in a[2].a.flat) if len(a) > 2 and isinstance(a[2], Cell) else []:
        tests = {"positive": lambda: np.all(x > 0), "nonnegative": lambda: np.all(x >= 0), "scalar": lambda: x.size == 1,
                 "vector": lambda: x.size >= 1 and 1 in x.shape, "integer": lambda: np.all(x == np.floor(x)),
                 "nonempty": lambda: x.size > 0, "finite": lambda: np.all(np.isfinite(x)), "real": lambda: not np.iscomplexobj(x),
                 "nonzero": lambda: np.all(x != 0), "row": lambda: x.ndim == 2 and x.shape[0] == 1,
                 "column": lambda: x.ndim == 2 and x.shape[1] == 1, "nonnan": lambda: not np.any(np.isnan(x))}
        if attr in tests and not tests[attr]():
            raise MError(f"La valeur doit être « {attr} ».")


@builtin("validatestring", "s = validatestring(texte, {'choix1', 'choix2'})")
def _validatestring(it, a, n):
    word = as_text(a[0]).lower()
    choices = [text_of(c) for c in a[1].a.flat]
    found = [c for c in choices if c.lower().startswith(word)]
    if not found:
        raise MError(f"« {as_text(a[0])} » n'est pas un choix valide : {', '.join(choices)}.")
    return Char.of(found[0])


@builtin("addpath", "addpath('dossier')")
def _addpath(it, a, n):
    paths = getattr(it, "extra_paths", [])
    for v in a:
        folder = os.path.abspath(os.path.join(it.cwd, as_text(v)))
        if not os.path.isdir(folder):
            raise MError(f"Dossier introuvable : « {as_text(v)} ».")
        if folder not in paths:
            paths.append(folder)
    it.extra_paths = paths


@builtin("rmpath", "rmpath('dossier')")
def _rmpath(it, a, n):
    folder = os.path.abspath(os.path.join(it.cwd, as_text(a[0])))
    it.extra_paths = [p for p in getattr(it, "extra_paths", []) if p != folder]


@builtin("path", "path")
def _path(it, a, n):
    it.write("\n".join([it.cwd] + getattr(it, "extra_paths", [])) + "\n")


builtin("filesep", "filesep")(lambda it, a, n: Char.of(os.sep))
builtin("pathsep", "pathsep")(lambda it, a, n: Char.of(os.pathsep))


@builtin("fileparts", "[dossier, nom, extension] = fileparts(chemin)")
def _fileparts(it, a, n):
    p = as_text(a[0])
    folder, base = os.path.split(p)
    name, ext = os.path.splitext(base)
    return [Char.of(folder), Char.of(name), Char.of(ext)]


@builtin("which", "which nom")
def _which(it, a, n):
    name = as_text(a[0])
    if name in it.scope.vars:
        it.write(f"{name} est une variable.\n")
    elif it.find_function(name) is not None:
        found = it.find_function(name)
        it.write((found if isinstance(found, str) else name + " (fonction locale)") + "\n")
    elif name in BUILTINS:
        it.write(f"{name} est une fonction intégrée de MiniLab.\n")
    else:
        it.write(f"« {name} » est introuvable.\n")


# ================================================================ fichiers
def open_files(it):
    if not hasattr(it, "files"):
        it.files = {}
    return it.files


def real_path(it, name):
    return os.path.join(it.cwd, name)


@builtin("fopen", "fid = fopen('fichier', 'r' | 'w' | 'a')")
def _fopen(it, a, n):
    files, mode = open_files(it), as_text(a[1]) if len(a) > 1 else "r"
    mode = mode.replace("t", "").replace("b", "")
    if mode not in ("r", "w", "a", "r+", "w+", "a+"):
        raise MError("fopen : mode inconnu (utilisez 'r', 'w' ou 'a').")
    path = real_path(it, as_text(a[0]))
    if mode != "r":
        check_write(path)
    if len(files) >= 20:
        raise MError("Trop de fichiers ouverts (20) : fermez-en avec fclose.")
    if mode.startswith("w") and os.path.exists(path):
        answer = it.read(f"Le fichier « {as_text(a[0])} » existe : le remplacer ? (o/n) ")
        if str(answer).strip().lower() not in ("o", "oui", "y", "yes"):
            return num(-1.0)
    try:
        handle = open(path, mode, encoding="utf-8", newline="")
    except OSError:
        return num(-1.0)
    fid = max(list(files) + [2]) + 1
    files[fid] = handle
    return num(float(fid))


def get_file(it, v):
    fid = int(scalar(v))
    handle = open_files(it).get(fid)
    if handle is None:
        raise MError("Identifiant de fichier invalide : fichier non ouvert (ou déjà fermé).")
    return handle


@builtin("fclose", "fclose(fid) // fclose('all')")
def _fclose(it, a, n):
    files = open_files(it)
    if isinstance(a[0], Char):
        for h in files.values():
            h.close()
        files.clear()
    else:
        get_file(it, a[0]).close()
        files.pop(int(scalar(a[0])))
    return num(0.0) if n else None


def read_line(it, a, keep):
    handle = get_file(it, a[0])
    line = handle.readline()
    if line == "":
        return num(-1.0)
    return Char.of(line if keep else line.rstrip("\r\n"))


builtin("fgetl", "ligne = fgetl(fid)")(lambda it, a, n: read_line(it, a, False))
builtin("fgets", "ligne = fgets(fid)")(lambda it, a, n: read_line(it, a, True))


@builtin("feof", "fin = feof(fid)")
def _feof(it, a, n):
    handle = get_file(it, a[0])
    here = handle.tell()
    at_end = handle.read(1) == ""
    handle.seek(here)
    return bool_(at_end)


@builtin("frewind", "frewind(fid)")
def _frewind(it, a, n):
    get_file(it, a[0]).seek(0)


@builtin("fputs", "fputs(fid, texte)")
def _fputs(it, a, n):
    get_file(it, a[0]).write(as_text(a[1]))


@builtin("fwrite", "fwrite(fid, texte)")
def _fwrite(it, a, n):
    handle = get_file(it, a[0])
    handle.write(as_text(a[1]) if isinstance(a[1], Char) else "".join(chr(int(c)) for c in numeric(a[1]).flat))


@builtin("fileread", "texte = fileread('fichier')")
def _fileread(it, a, n):
    path = real_path(it, as_text(a[0]))
    if not os.path.isfile(path):
        raise MError(f"Fichier introuvable : « {as_text(a[0])} ».")
    if os.path.getsize(path) > 20_000_000:
        raise MError("Fichier trop gros (20 Mo au plus).")
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return Char.of(f.read())


@builtin("type", "type fichier")
def _type(it, a, n):
    name = as_text(a[0])
    for candidate in (name, name + ".m"):
        if os.path.isfile(real_path(it, candidate)):
            it.write(_fileread(it, [Char.of(candidate)], 1).text() + "\n")
            return
    raise MError(f"Fichier introuvable : « {name} ».")


@builtin("delete", "delete fichier")
def _delete(it, a, n):
    name = as_text(a[0])
    path = real_path(it, name)
    if not os.path.isfile(path):
        raise MError(f"Fichier introuvable : « {name} ».")
    if str(it.read(f"Supprimer définitivement « {name} » ? (o/n) ")).strip().lower() not in ("o", "oui", "y", "yes"):
        it.write("Suppression annulée.\n")
        return
    check_write(path)
    os.remove(path)


_old_fprintf = BUILTINS["fprintf"]


@builtin("fprintf", "fprintf(format, valeurs) // fprintf(fid, format, valeurs)")
def _fprintf(it, a, n):
    if len(a) > 1 and not isinstance(a[0], Char) and size_of(a[0]) == (1, 1):
        fid = int(scalar(a[0]))
        if fid in (1, 2):
            return _old_fprintf(it, a[1:], n)
        get_file(it, a[0]).write(format_text(as_text(a[1], "Le format"), a[2:]))
        return None
    return _old_fprintf(it, a, n)


NUMBER = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?"


def scan(text, fmt):
    parts = re.findall(r"%\*?\d*(?:\.\d+)?[diufgeEsc]|%%|\s+|[^%\s]+", fmt)
    values, pos, progressed = [], 0, True
    while progressed and pos < len(text):
        progressed = False
        for part in parts:
            if part.isspace():
                pos = len(text) - len(text[pos:].lstrip())
                continue
            if part == "%%":
                part = "%"
            if part.startswith("%") and len(part) > 1:
                conv, skip = part[-1], "*" in part
                if conv != "c":
                    pos = len(text) - len(text[pos:].lstrip())
                pattern = {"d": r"[+-]?\d+", "i": r"[+-]?\d+", "u": r"\d+", "s": r"\S+", "c": r"."}.get(conv, NUMBER + r"|[+-]?(?:inf|nan)")
                m = re.compile(pattern, re.I | re.S).match(text, pos)
                if not m:
                    return values
                pos, progressed = m.end(), True
                if not skip:
                    if conv in "sc":
                        values += [float(ord(ch)) for ch in m.group(0)]
                    else:
                        values.append(float(m.group(0)))
            else:
                pos = len(text) - len(text[pos:].lstrip())
                if not text.startswith(part, pos):
                    return values
                pos += len(part)
            if pos >= len(text):
                break
    return values


def shaped(values, size):
    if not size:
        return column(values)
    dims = numeric(size).flatten()
    rows = int(dims[0])
    cols = int(math.ceil(len(values) / rows)) if len(dims) < 2 or math.isinf(dims[1]) else int(dims[1])
    padded = list(values[:rows * cols]) + [0.0] * (rows * cols - len(values[:rows * cols]))
    return np.array(padded, dtype=float).reshape((cols, rows)).T


@builtin("sscanf", "x = sscanf(texte, '%d %f', [m n])")
def _sscanf(it, a, n):
    return num(shaped(scan(as_text(a[0]), as_text(a[1])), a[2] if len(a) > 2 else None))


@builtin("fscanf", "x = fscanf(fid, '%f', [m n])")
def _fscanf(it, a, n):
    return num(shaped(scan(get_file(it, a[0]).read(), as_text(a[1])), a[2] if len(a) > 2 else None))


# ================================================================ calcul
def vec(v):
    return numeric(v).astype(float)


@builtin("logspace", "x = logspace(a, b, n)")
def _logspace(it, a, n):
    return num(row(np.logspace(scalar(a[0]), scalar(a[1]), int(scalar(a[2])) if len(a) > 2 else 50)))


@builtin("linsolve", "x = linsolve(A, b)")
def _linsolve(it, a, n):
    A, b = vec(a[0]), vec(a[1])
    if A.shape[0] == A.shape[1]:
        try:
            return num(np.linalg.solve(A, b))
        except np.linalg.LinAlgError:
            raise MError("linsolve : la matrice est singulière, le système n'a pas de solution unique.")
    return num(np.linalg.lstsq(A, b, rcond=None)[0])


def top_k(a, largest):
    x = vec(a[0]).flatten()
    k = min(int(scalar(a[1])), x.size)
    order = np.argsort(-x if largest else x, kind="stable")[:k]
    values = x[order].reshape((-1, 1) if vec(a[0]).shape[1] == 1 and vec(a[0]).shape[0] > 1 else (1, -1))
    return [num(values), num((order + 1).astype(float).reshape(values.shape))]


builtin("maxk", "m = maxk(x, k)")(lambda it, a, n: top_k(a, True))
builtin("mink", "m = mink(x, k)")(lambda it, a, n: top_k(a, False))
builtin("nonzeros", "v = nonzeros(A)")(lambda it, a, n: num(column(vec(a[0]).T[vec(a[0]).T != 0])))
builtin("squeeze", "B = squeeze(A)")(lambda it, a, n: a[0])
builtin("nextpow2", "p = nextpow2(x)")(lambda it, a, n: num(np.ceil(np.log2(np.maximum(np.abs(vec(a[0])), 1e-300)))))
builtin("sinc", "y = sinc(x)")(lambda it, a, n: num(np.sinc(vec(a[0]))))
builtin("range", "r = range(x)")(lambda it, a, n: num(np.ptp(vec(a[0]), axis=0 if vec(a[0]).shape[0] > 1 else 1, keepdims=True)))
builtin("realsqrt", "y = realsqrt(x)")(lambda it, a, n: num(np.sqrt(vec(a[0]))) if np.all(vec(a[0]) >= 0) else (_ for _ in ()).throw(MError("realsqrt : les valeurs doivent être positives.")))
builtin("reallog", "y = reallog(x)")(lambda it, a, n: num(np.log(vec(a[0]))) if np.all(vec(a[0]) > 0) else (_ for _ in ()).throw(MError("reallog : les valeurs doivent être positives.")))
builtin("realpow", "z = realpow(x, y)")(lambda it, a, n: num(np.power(vec(a[0]), vec(a[1]))))
builtin("rcond", "r = rcond(A)")(lambda it, a, n: num(1.0 / np.linalg.cond(vec(a[0]), 1)))
builtin("fft", "Y = fft(x)")(lambda it, a, n: num(np.fft.fft(numeric(a[0]), int(scalar(a[1])) if len(a) > 1 else None, axis=0 if numeric(a[0]).shape[0] > 1 else 1)))
builtin("ifft", "x = ifft(Y)")(lambda it, a, n: num(np.fft.ifft(numeric(a[0]), axis=0 if numeric(a[0]).shape[0] > 1 else 1)))
builtin("rms", "r = rms(x)")(BUILTINS["rms"]) if "rms" in BUILTINS else None


def bits(name, op):
    def f(it, a, n):
        x, y = vec(a[0]), vec(a[1])
        if np.any(x < 0) or np.any(y < 0) or np.any(x != np.floor(x)) or np.any(y != np.floor(y)):
            raise MError(f"{name} : les valeurs doivent être des entiers positifs ou nuls.")
        return num(op(x.astype(np.uint64), y.astype(np.uint64)).astype(float))
    builtin(name, f"c = {name}(a, b)")(f)


bits("bitand", np.bitwise_and)
bits("bitor", np.bitwise_or)
bits("bitxor", np.bitwise_xor)


@builtin("bitshift", "c = bitshift(a, k)")
def _bitshift(it, a, n):
    x, k = vec(a[0]).astype(np.int64), vec(a[1]).astype(np.int64)
    return num(np.where(k >= 0, x << np.maximum(k, 0), x >> np.maximum(-k, 0)).astype(float))


@builtin("svd", "s = svd(A) // [U, S, V] = svd(A)")
def _svd(it, a, n):
    if n <= 1:
        return num(column(np.linalg.svd(vec(a[0]), compute_uv=False)))
    u, s, vt = np.linalg.svd(vec(a[0]))
    S = np.zeros(vec(a[0]).shape)
    S[:len(s), :len(s)] = np.diag(s)
    return [num(u), num(S), num(vt.T)]


@builtin("cov", "C = cov(x) // C = cov(x, y)")
def _cov(it, a, n):
    x = vec(a[0])
    if len(a) > 1:
        return num(np.cov(x.flatten(), vec(a[1]).flatten()))
    return num(np.atleast_2d(np.cov(x.flatten() if 1 in x.shape else x, rowvar=False)))


@builtin("corrcoef", "R = corrcoef(x, y) // R = corrcoef(A)")
def _corrcoef(it, a, n):
    if len(a) > 1:
        return num(np.corrcoef(vec(a[0]).flatten(), vec(a[1]).flatten()))
    return num(np.atleast_2d(np.corrcoef(vec(a[0]), rowvar=False)))


@builtin("corr", "r = corr(x, y)")
def _corr(it, a, n):
    x, y = vec(a[0]), vec(a[1])
    if 1 in x.shape and 1 in y.shape:
        return num(np.corrcoef(x.flatten(), y.flatten())[0, 1])
    return num(np.array([[np.corrcoef(x[:, i], y[:, j])[0, 1] for j in range(y.shape[1])] for i in range(x.shape[1])]))


def moment(x, k):
    x = x.flatten()
    d = x - x.mean()
    return np.mean(d ** k) / np.mean(d ** 2) ** (k / 2)


builtin("skewness", "s = skewness(x)")(lambda it, a, n: num(moment(vec(a[0]), 3)))
builtin("kurtosis", "k = kurtosis(x)")(lambda it, a, n: num(moment(vec(a[0]), 4)))


@builtin("bounds", "[mn, mx] = bounds(x)")
def _bounds(it, a, n):
    x = vec(a[0])
    return [num(x.min()), num(x.max())]


@builtin("normalize", "z = normalize(x)")
def _normalize(it, a, n):
    x = vec(a[0])
    return num((x - x.mean(axis=0 if x.shape[0] > 1 else 1, keepdims=True)) / x.std(axis=0 if x.shape[0] > 1 else 1, ddof=1, keepdims=True))


@builtin("movmean", "y = movmean(x, k)")
def _movmean(it, a, n):
    x, k = vec(a[0]).flatten(), int(scalar(a[1]))
    before, after = (k // 2, k // 2) if k % 2 else (k // 2, k // 2 - 1)
    out = [x[max(0, i - before):i + after + 1].mean() for i in range(x.size)]
    return num(np.array(out).reshape(vec(a[0]).shape))


@builtin("rmmissing", "B = rmmissing(A)")
def _rmmissing(it, a, n):
    x = vec(a[0])
    if 1 in x.shape:
        flat = x.flatten()
        flat = flat[~np.isnan(flat)]
        return num(flat.reshape((1, -1) if x.shape[0] == 1 else (-1, 1)))
    return num(x[~np.isnan(x).any(axis=1)])


builtin("ismissing", "tf = ismissing(A)")(lambda it, a, n: num(np.isnan(vec(a[0]))))


@builtin("gradient", "g = gradient(f) // g = gradient(f, h)")
def _gradient(it, a, n):
    f = vec(a[0])
    h = scalar(a[1]) if len(a) > 1 and numeric(a[1]).size == 1 else (np.diff(vec(a[1]).flatten()).mean() if len(a) > 1 else 1.0)
    if 1 in f.shape:
        return num(np.gradient(f.flatten(), h).reshape(f.shape))
    gy, gx = np.gradient(f, h)
    return [num(gx), num(gy)]


@builtin("ndgrid", "[X, Y] = ndgrid(x, y)")
def _ndgrid(it, a, n):
    x = vec(a[0]).flatten()
    y = vec(a[1]).flatten() if len(a) > 1 else x
    X, Y = np.meshgrid(x, y, indexing="ij")
    return [num(X), num(Y)]


def _slopes_spline(x, y):
    """Pentes d'une spline cubique « not-a-knot » (celle de MATLAB), sans dépendre de scipy."""
    n = len(x)
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    if n == 2:
        return np.array([d[0], d[0]])
    if n == 3:
        c = np.polyfit(x, y, 2)
        return 2 * c[0] * x + c[1]
    A, b = np.zeros((n, n)), np.zeros(n)
    A[0, 0], A[0, 1] = h[1], h[0] + h[1]
    b[0] = ((h[0] + 2 * (h[0] + h[1])) * h[1] * d[0] + h[0] ** 2 * d[1]) / (h[0] + h[1])
    for k in range(1, n - 1):
        A[k, k - 1], A[k, k], A[k, k + 1] = h[k], 2 * (h[k - 1] + h[k]), h[k - 1]
        b[k] = 3 * (h[k] * d[k - 1] + h[k - 1] * d[k])
    D = h[-1] + h[-2]
    A[-1, -2], A[-1, -1] = D, h[-2]
    b[-1] = (h[-1] ** 2 * d[-2] + (2 * D + h[-1]) * h[-2] * d[-1]) / D
    return np.linalg.solve(A, b)


def _slopes_pchip(x, y):
    n = len(x)
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    if n == 2:
        return np.array([d[0], d[0]])
    s = np.zeros(n)
    for k in range(1, n - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            s[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])

    def end(h0, h1, d0, d1):
        v = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
        if np.sign(v) != np.sign(d0):
            return 0.0
        if np.sign(d0) != np.sign(d1) and abs(v) > 3 * abs(d0):
            return 3 * d0
        return v
    s[0], s[-1] = end(h[0], h[1], d[0], d[1]), end(h[-1], h[-2], d[-1], d[-2])
    return s


def interpolator(kind):
    def f(it, a, n):
        x, y, xi = vec(a[0]).flatten(), vec(a[1]).flatten(), vec(a[2])
        if len(a) == 2:
            raise MError(f"{kind} : donnez x, y puis les points où calculer : {kind}(x, y, xi).")
        if len(x) != len(y) or len(x) < 2:
            raise MError(f"{kind} : x et y doivent avoir la même taille (au moins 2 points).")
        order = np.argsort(x)
        x, y = x[order], y[order]
        if np.any(np.diff(x) <= 0):
            raise MError(f"{kind} : les valeurs de x doivent être toutes différentes.")
        s = _slopes_spline(x, y) if kind == "spline" else _slopes_pchip(x, y)
        q = np.asarray(xi, dtype=float)
        k = np.clip(np.searchsorted(x, q, side="right") - 1, 0, len(x) - 2)
        h = x[k + 1] - x[k]
        t = (q - x[k]) / h
        h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
        return num(h00 * y[k] + h10 * h * s[k] + h01 * y[k + 1] + h11 * h * s[k + 1])
    return f


builtin("spline", "yi = spline(x, y, xi)")(interpolator("spline"))
builtin("pchip", "yi = pchip(x, y, xi)")(interpolator("pchip"))


@builtin("interp2", "zi = interp2(x, y, Z, xi, yi)")
def _interp2(it, a, n):
    """Interpolation linéaire sur une grille (hors de la grille : NaN), en numpy seul."""
    x, y, Z = vec(a[0]).flatten(), vec(a[1]).flatten(), vec(a[2])
    xi, yi = vec(a[3]), vec(a[4])
    if Z.shape != (len(y), len(x)):
        raise MError("interp2 : Z doit avoir autant de lignes que y et de colonnes que x.")
    if xi.shape != yi.shape and 1 in xi.shape and 1 in yi.shape:
        xi, yi = np.meshgrid(xi.flatten(), yi.flatten())
    qx, qy = xi.astype(float).flatten(), yi.astype(float).flatten()
    out = np.full(qx.shape, np.nan)
    ok = (qx >= x[0]) & (qx <= x[-1]) & (qy >= y[0]) & (qy <= y[-1])
    i = np.clip(np.searchsorted(x, qx[ok], side="right") - 1, 0, len(x) - 2)
    j = np.clip(np.searchsorted(y, qy[ok], side="right") - 1, 0, len(y) - 2)
    tx, ty = (qx[ok] - x[i]) / (x[i + 1] - x[i]), (qy[ok] - y[j]) / (y[j + 1] - y[j])
    out[ok] = (Z[j, i] * (1 - tx) * (1 - ty) + Z[j, i + 1] * tx * (1 - ty) +
               Z[j + 1, i] * (1 - tx) * ty + Z[j + 1, i + 1] * tx * ty)
    return num(out.reshape(xi.shape))


for _alias, _target in (("quad", "integral"), ("quadl", "integral"), ("quadgk", "integral"), ("dblquad", "integral2")):
    if _target in BUILTINS:
        BUILTINS[_alias] = BUILTINS[_target]


def polar_funcs():
    def pair(name, forward):
        def f(it, a, n):
            x, y = vec(a[0]), vec(a[1])
            first, second = forward(x, y)
            return [num(first), num(second)]
        builtin(name, f"[a, b] = {name}(x, y)")(f)
    pair("cart2pol", lambda x, y: (np.arctan2(y, x), np.hypot(x, y)))
    pair("pol2cart", lambda t, r: (r * np.cos(t), r * np.sin(t)))


polar_funcs()


@builtin("unwrap", "q = unwrap(p)")
def _unwrap(it, a, n):
    return num(np.unwrap(vec(a[0]), axis=0 if vec(a[0]).shape[0] > 1 else 1))


@builtin("strtok", "[mot, reste] = strtok(texte, separateurs)")
def _strtok(it, a, n):
    text = as_text(a[0])
    delims = as_text(a[1]) if len(a) > 1 else " \t\n\v\f\r\0"
    start = 0
    while start < len(text) and text[start] in delims:
        start += 1
    end = start
    while end < len(text) and text[end] not in delims:
        end += 1
    return [Char.of(text[start:end]), Char.of(text[end:])]


@builtin("strip", "s = strip(texte)")
def _strip(it, a, n):
    return Char.of(as_text(a[0]).strip())


@builtin("structfun", "r = structfun(f, s) // r = structfun(f, s, 'UniformOutput', false)")
def _structfun(it, a, n):
    s = a[1]
    if not isinstance(s, Struct):
        raise MError("structfun attend une structure en second argument.")
    uniform = True
    if len(a) >= 4 and as_text(a[2]).lower() == "uniformoutput":
        uniform = bool(scalar(a[3]))
    results = [it.call(a[0], [v], 1)[0] for v in s.f.values()]
    if uniform:
        return num(column([scalar(r) for r in results]))
    return Struct(dict(zip(s.f.keys(), results)))


@builtin("rat", "texto = rat(x)")
def _rat(it, a, n):
    from fractions import Fraction
    f = Fraction(scalar(a[0])).limit_denominator(10000)
    return Char.of(str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}")


# ================================================================ dates
EPOCH = datetime.datetime(1, 1, 1)


def to_datetime(number):
    return EPOCH + datetime.timedelta(days=float(number) - 367)


@builtin("datenum", "n = datenum(annee, mois, jour, h, min, s) // n = datenum([a m j h mi s])")
def _datenum(it, a, n):
    parts = [float(x) for x in (numeric(a[0]).flatten() if len(a) == 1 else [scalar(v) for v in a])]
    parts += [0.0] * (6 - len(parts))
    y, m, d, h, mi, s = parts[:6]
    year, month = int(y) + (int(m) - 1) // 12, (int(m) - 1) % 12 + 1
    base = datetime.date(year, month, 1).toordinal() + 366
    return num(base + d - 1 + (h + (mi + s / 60.0) / 60.0) / 24.0)


MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
EN_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@builtin("datestr", "s = datestr(n) // s = datestr(n, 'yyyy-mm-dd HH:MM:SS')")
def _datestr(it, a, n):
    moment = to_datetime(scalar(a[0]))
    fmt = as_text(a[1]) if len(a) > 1 and isinstance(a[1], Char) else (
        "dd-mmm-yyyy" if moment.hour == moment.minute == moment.second == 0 else "dd-mmm-yyyy HH:MM:SS")

    def piece(m):
        t = m.group(0)
        return {"yyyy": f"{moment.year:04d}", "yy": f"{moment.year % 100:02d}", "mmmm": EN_MONTHS[moment.month - 1],
                "mmm": EN_MONTHS[moment.month - 1][:3], "mm": f"{moment.month:02d}", "dddd": EN_DAYS[moment.weekday()],
                "ddd": EN_DAYS[moment.weekday()][:3], "dd": f"{moment.day:02d}", "HH": f"{moment.hour:02d}",
                "MM": f"{moment.minute:02d}", "SS": f"{moment.second:02d}", "FFF": f"{moment.microsecond // 1000:03d}"}[t]
    return Char.of(re.sub(r"yyyy|yy|mmmm|mmm|mm|dddd|ddd|dd|HH|MM|SS|FFF", piece, fmt))


@builtin("etime", "secondes = etime(t1, t0)")
def _etime(it, a, n):
    t1, t0 = numeric(a[0]).flatten(), numeric(a[1]).flatten()
    stamp = lambda t: datetime.datetime(int(t[0]), int(t[1]), int(t[2]), int(t[3]), int(t[4])) + datetime.timedelta(seconds=float(t[5]))
    return num((stamp(t1) - stamp(t0)).total_seconds())


builtin("cputime", "t = cputime")(lambda it, a, n: num(time.process_time()))


# ================================================================ graphiques
def axes_handle(it):
    return it.figures.handle(it.figures.axes())


def get_object(it, v):
    key = float(scalar(v))
    if key in it.figures.handles:
        return it.figures.handles[key]
    if int(key) == key and int(key) in it.figures.figs:
        return it.figures.figs[int(key)]
    raise MError("Identifiant graphique invalide (la figure a peut-être été fermée).")


@builtin("gcf", "f = gcf")
def _gcf(it, a, n):
    if it.figures.current is None:
        it.figures.figure()
    return num(float(it.figures.current))


@builtin("gca", "ax = gca")
def _gca(it, a, n):
    return num(axes_handle(it))


@builtin("axes", "ax = axes")
def _axes(it, a, n):
    return num(axes_handle(it))


def color_of(v):
    return text_of(v) if isinstance(v, Char) else tuple(float(c) for c in numeric(v).flat)


def on_off(v):
    return text_of(v).lower() == "on"


LINE_PROPS = {"color": "color", "linewidth": "linewidth", "linestyle": "linestyle", "marker": "marker",
              "markersize": "markersize", "displayname": "label", "visible": None}


@builtin("set", "set(h, 'Propriété', valeur, …)")
def _set(it, a, n):
    obj, pairs = get_object(it, a[0]), a[1:]
    if len(pairs) % 2:
        raise MError("set : donnez des paires « propriété, valeur ».")
    for k in range(0, len(pairs), 2):
        key, value = text_of(pairs[k]).lower(), pairs[k + 1]
        if hasattr(obj, "set_xdata"):                              # ligne
            if key == "xdata":
                obj.set_xdata(numeric(value).flatten())
            elif key == "ydata":
                obj.set_ydata(numeric(value).flatten())
            elif key == "visible":
                obj.set_visible(on_off(value))
            elif key in LINE_PROPS:
                getattr(obj, "set_" + LINE_PROPS[key])(color_of(value) if key == "color" else
                                                       text_of(value) if isinstance(value, Char) else scalar(value))
            else:
                raise MError(f"set : propriété « {text_of(pairs[k])} » non prise en charge pour une ligne.")
        elif hasattr(obj, "set_xlim"):                             # axes
            actions = {"xlim": lambda: obj.set_xlim(*numeric(value).flat), "ylim": lambda: obj.set_ylim(*numeric(value).flat),
                       "xtick": lambda: obj.set_xticks(numeric(value).flatten()), "ytick": lambda: obj.set_yticks(numeric(value).flatten()),
                       "xscale": lambda: obj.set_xscale(text_of(value)), "yscale": lambda: obj.set_yscale(text_of(value)),
                       "xgrid": lambda: obj.xaxis.grid(on_off(value)), "ygrid": lambda: obj.yaxis.grid(on_off(value)),
                       "title": lambda: obj.set_title(text_of(value)),
                       "fontsize": lambda: [t.set_fontsize(scalar(value)) for t in obj.get_xticklabels() + obj.get_yticklabels()
                                            + [obj.title, obj.xaxis.label, obj.yaxis.label]]}
            if key not in actions:
                raise MError(f"set : propriété « {text_of(pairs[k])} » non prise en charge pour des axes.")
            actions[key]()
        else:                                                      # figure
            if key == "name":
                obj.set_label(text_of(value))
            else:
                raise MError(f"set : propriété « {text_of(pairs[k])} » non prise en charge pour une figure.")
        it.figures.dirty.add(it.figures.current)


@builtin("get", "valeur = get(h, 'Propriété')")
def _get(it, a, n):
    obj, key = get_object(it, a[0]), text_of(a[1]).lower()
    if hasattr(obj, "get_xdata"):
        table = {"xdata": lambda: num(row(obj.get_xdata())), "ydata": lambda: num(row(obj.get_ydata())),
                 "color": lambda: num(row(np.array(__import__("matplotlib.colors", fromlist=["x"]).to_rgb(obj.get_color())))),
                 "linewidth": lambda: num(obj.get_linewidth()), "linestyle": lambda: Char.of(obj.get_linestyle()),
                 "marker": lambda: Char.of(obj.get_marker()), "markersize": lambda: num(obj.get_markersize()),
                 "displayname": lambda: Char.of(obj.get_label())}
    elif hasattr(obj, "get_xlim"):
        table = {"xlim": lambda: num(row(np.array(obj.get_xlim()))), "ylim": lambda: num(row(np.array(obj.get_ylim()))),
                 "title": lambda: Char.of(obj.get_title()), "xtick": lambda: num(row(np.array(obj.get_xticks()))),
                 "ytick": lambda: num(row(np.array(obj.get_yticks())))}
    else:
        table = {"name": lambda: Char.of(obj.get_label() if hasattr(obj, "get_label") else ""),
                 "number": lambda: num(float(it.figures.current))}
    if key not in table:
        raise MError(f"get : propriété « {text_of(a[1])} » non prise en charge.")
    return table[key]()


@builtin("line", "line(x, y)")
def _line(it, a, n):
    ax = it.figures.axes()
    lines = ax.plot(numeric(a[0]).flatten(), numeric(a[1]).flatten())
    return [num(float(it.figures.handle(lines[0])))] if n else None


@builtin("patch", "patch(x, y, 'couleur')")
def _patch(it, a, n):
    color = color_of(a[2]) if len(a) > 2 else "tab:blue"
    it.figures.axes().fill(numeric(a[0]).flatten(), numeric(a[1]).flatten(), color=color)


def save_figure(it, path, kind=None):
    fig = it.figures.figs.get(it.figures.current)
    if fig is None:
        raise MError("Aucune figure à enregistrer : tracez d'abord quelque chose.")
    ext = (kind or os.path.splitext(path)[1][1:] or "png").lower()
    if ext not in ("png", "pdf", "svg"):
        raise MError("Formats d'image disponibles : png, pdf, svg.")
    if not os.path.splitext(path)[1]:
        path += "." + ext
    full = real_path(it, path)
    if os.path.exists(full) and str(it.read(f"« {path} » existe : le remplacer ? (o/n) ")).strip().lower() not in ("o", "oui", "y", "yes"):
        it.write("Enregistrement annulé.\n")
        return
    check_write(full)
    fig.tight_layout()
    try:
        pdf.enregistrer(fig, full, ext, "figure")
    except ValueError as e:
        raise MError(str(e))
    it.write(f"Figure enregistrée : {path}\n")


@builtin("saveas", "saveas(gcf, 'figure.png')")
def _saveas(it, a, n):
    save_figure(it, as_text(a[1]), as_text(a[2]).lower() if len(a) > 2 else None)


@builtin("print", "print('-dpng', 'figure')")
def _print(it, a, n):
    kinds = {"-dpng": "png", "-dpdf": "pdf", "-dsvg": "svg"}
    words = [text_of(v) for v in a if isinstance(v, Char)]
    kind = next((kinds[w] for w in words if w in kinds), None)
    names = [w for w in words if not w.startswith("-")]
    if not names:
        raise MError("print : indiquez le nom du fichier, par exemple print('-dpng', 'figure').")
    save_figure(it, names[0], kind)


@builtin("yyaxis", "yyaxis left | right")
def _yyaxis(it, a, n):
    fig = it.figures.figs.get(it.figures.current) or it.figures.figure(1)
    side = as_text(a[0]).lower()
    if side not in ("left", "right"):
        raise MError("yyaxis : choisissez « left » ou « right ».")
    base = it.figures.axes()
    twins = getattr(fig, "_minilab_twin", None)
    if side == "right":
        if twins is None:
            twins = (base, base.twinx())
            fig._minilab_twin = twins
        fig.sca(twins[1])
    elif twins is not None:
        fig.sca(twins[0])


@builtin("zlim", "zlim([a b])")
def _zlim(it, a, n):
    ax = it.figures.axes()
    if not hasattr(ax, "set_zlim"):
        raise MError("zlim : le graphique courant n'est pas en 3D.")
    ax.set_zlim(*numeric(a[0]).flat)


@builtin("shading", "shading interp")
def _shading(it, a, n):
    mode = as_text(a[0]).lower() if a else "faceted"
    if mode not in ("faceted", "flat", "interp"):
        raise MError("shading : choisissez faceted, flat ou interp.")
    ax = it.figures.axes()
    for coll in ax.collections:                         # faceted garde le quadrillage noir de surf ; flat et interp l'enlèvent
        try:
            coll.set_edgecolor("#3a4458" if mode == "faceted" else "none")
        except Exception:
            pass
    it.figures.dirty.add(it.figures.current)
    return None


_CMAPS = {"parula": "parula", "jet": "jet", "hot": "hot", "gray": "gray", "cool": "cool", "spring": "spring",
          "summer": "summer", "autumn": "autumn", "winter": "winter", "bone": "bone", "copper": "copper",
          "hsv": "hsv", "viridis": "viridis", "turbo": "turbo", "pink": "pink"}


def _cmap_function(label, mpl_name):
    @builtin(label, f"C = {label}(n)")
    def f(it, a, n):
        import matplotlib
        count = int(scalar(a[0])) if a else 64
        if label == "jet":
            from .fonctions import jet_colors
            return num(jet_colors(count))
        from .fonctions import style_matlab
        style_matlab()
        return num(np.asarray(matplotlib.colormaps[mpl_name](np.linspace(0, 1, count))[:, :3], dtype=float))
    return f


for _label, _mpl in _CMAPS.items():
    _cmap_function(_label, _mpl)


@builtin("colormap", "colormap(nom) // colormap(jet) // colormap(M)")
def _colormap(it, a, n):
    import matplotlib
    ax = it.figures.axes()
    if a and not isinstance(a[0], Char):
        m = numeric(a[0])
        if m.ndim != 2 or m.shape[1] != 3:
            raise MError("colormap attend un nom ou une matrice à 3 colonnes (rouge, vert, bleu entre 0 et 1).")
        cmap = matplotlib.colors.ListedColormap(np.clip(m.astype(float), 0, 1))
    else:
        name = as_text(a[0]).lower() if a else "parula"
        cmap = _CMAPS.get(name, name)
        from .fonctions import style_matlab
        style_matlab()
    try:
        for obj in list(ax.images) + list(ax.collections):
            obj.set_cmap(cmap)
    except ValueError:
        raise MError(f"colormap : « {name} » inconnu (essayez jet, parula, hot, gray, cool).")
    it.figures.dirty.add(it.figures.current)


@builtin("pcolor", "pcolor(X, Y, C)")
def _pcolor(it, a, n):
    ax = it.figures.axes(True)
    data = [numeric(v) for v in a[:3]]
    ax.pcolormesh(*(data if len(data) == 3 else [data[0]]), shading="auto")


@builtin("quiver", "quiver(x, y, u, v)")
def _quiver(it, a, n):
    it.figures.axes(True).quiver(*(numeric(v) for v in a[:4]), color="#257de0")


@builtin("polarplot", "polarplot(theta, r)")
def _polarplot(it, a, n):
    fig = it.figures.figs.get(it.figures.current) or it.figures.figure(1)
    ax = fig.gca()
    if ax.name != "polar":
        fig.delaxes(ax)
        ax = fig.add_subplot(111, projection="polar")
    ax.plot(numeric(a[0]).flatten(), numeric(a[1]).flatten())
    it.figures.dirty.add(it.figures.current)


BUILTINS["polar"] = BUILTINS["polarplot"]


@builtin("ishold", "tf = ishold")
def _ishold(it, a, n):
    return bool_(it.figures.current in it.figures.holding)


@builtin("ishandle", "tf = ishandle(h)")
def _ishandle(it, a, n):
    key = float(scalar(a[0]))
    return bool_(key in it.figures.handles or (int(key) == key and int(key) in it.figures.figs))


@builtin("msgbox", "msgbox('message')")
def _msgbox(it, a, n):
    it.write(as_text(a[0]) + "\n")


for _alias, _target in (("surfc", "surf"), ("meshc", "mesh"), ("image", "imagesc"), ("waitbar", "msgbox")):
    if _target in BUILTINS:
        BUILTINS[_alias] = BUILTINS[_target]


for _name in ("echo", "diary", "what", "keyboard", "fflush"):
    builtin(_name, _name)(lambda it, a, n: None)


# ================================================================ containers.Map
@builtin("containers.Map", "m = containers.Map() // m = containers.Map(clés, valeurs) // m = containers.Map('KeyType', 'double', 'ValueType', 'any')")
def _map(it, a, n):
    m = MapObj()
    if not a:
        return m
    options = {}
    while len(a) >= 2 and isinstance(a[-2], Char) and a[-2].text().lower() in ("keytype", "valuetype", "uniformvalues"):
        options[a[-2].text().lower()], a = a[-1], a[:-2]
    if "keytype" in options:
        m.key_type = text_of(options["keytype"])
        if m.key_type not in ("char", "double", "single", "int32", "uint32", "int8", "uint8", "int16", "uint16", "int64", "uint64"):
            raise MError("KeyType doit être 'char' ou un type numérique ('double', 'int32'…).")
        if m.key_type != "char":
            m.key_type = "double"
    if "valuetype" in options:
        m.value_type = text_of(options["valuetype"])
    if len(a) == 2:
        keys, values = a
        if isinstance(keys, Cell):
            klist = list(keys.a.flatten(order="F"))
            vlist = list(values.a.flatten(order="F")) if isinstance(values, Cell) else [values]
            if len(klist) != len(vlist):
                raise MError("containers.Map : il faut autant de clés que de valeurs.")
        else:
            klist, vlist = [keys], [values]
        if klist and not isinstance(klist[0], Char):
            m.key_type = "double"
        for k, v in zip(klist, vlist):
            m.d[m.key(k)] = v
    elif len(a) == 1:
        raise MError("containers.Map : donnez des clés ET des valeurs, ou 'KeyType' et 'ValueType'.")
    return m


def check_map(v, name):
    if not isinstance(v, MapObj):
        raise MError(f"{name} attend une Map (containers.Map) en premier argument.")
    return v


@builtin("isKey", "tf = isKey(m, clé)")
def _iskey(it, a, n):
    m = check_map(a[0], "isKey")
    if isinstance(a[1], Cell):
        return num(np.array([[m.key_type == ("char" if isinstance(k, Char) else "double") and m.key(k) in m.d
                              for k in a[1].a.flatten(order="F")]]))
    try:
        return bool_(m.key(a[1]) in m.d)
    except MError:
        return bool_(False)


@builtin("keys", "c = keys(m)")
def _keys(it, a, n):
    m = check_map(a[0], "keys")
    return cell_of([m.box(k) for k in m.sorted_keys()], (1, len(m.d)))


@builtin("values", "c = values(m) // c = values(m, {clé1, clé2})")
def _values(it, a, n):
    m = check_map(a[0], "values")
    if len(a) > 1:
        wanted = [m.key(k) for k in a[1].a.flatten(order="F")]
        missing = [k for k in wanted if k not in m.d]
        if missing:
            raise MError(f"La clé « {missing[0]} » n'existe pas dans la Map.")
    else:
        wanted = m.sorted_keys()
    return cell_of([m.d[k] for k in wanted], (1, len(wanted)))


@builtin("remove", "m = remove(m, clé)")
def _remove(it, a, n):
    m = check_map(a[0], "remove")
    for k in (a[1].a.flatten(order="F") if isinstance(a[1], Cell) else [a[1]]):
        key = m.key(k)
        if key not in m.d:
            raise MError("On ne peut pas supprimer une clé absente de la Map.")
        del m.d[key]
    return m


for _name in ("length", "numel", "isempty"):
    def wrap(old, name):
        def f(it, a, n):
            if a and isinstance(a[0], MapObj):
                count = len(a[0].d)
                return bool_(count == 0) if name == "isempty" else num(float(count))
            return old(it, a, n)
        return f
    builtin(_name, _name)(wrap(BUILTINS[_name], _name))


@builtin("isobject", "tf = isobject(x)")
def _isobject(it, a, n):
    return bool_(isinstance(a[0], MapObj))


# ================================================================ rng et unique complet
@builtin("rng", "rng(graine) // rng('default') // rng('shuffle')")
def _rng(it, a, n):
    if not a:
        return None
    if isinstance(a[0], Char):
        mode = a[0].text().lower()
        if mode == "shuffle":
            np.random.seed(None)
        elif mode == "default":
            np.random.seed(0)
        else:
            raise MError("rng : donnez un nombre (la graine), 'default' ou 'shuffle'.")
        return None
    seed = scalar(a[0])
    if seed < 0 or seed != int(seed) or seed >= 2 ** 32:
        raise MError("rng : la graine doit être un entier entre 0 et 2^32 - 1.")
    np.random.seed(int(seed))


@builtin("unique", "u = unique(x) // [u, i, j] = unique(x) // unique(x, 'stable') // unique(A, 'rows')")
def _unique_full(it, a, n):
    opts = [x.text().lower() for x in a[1:] if isinstance(x, Char)]
    stable, rows, last = "stable" in opts, "rows" in opts, "last" in opts
    x = a[0]
    if isinstance(x, Cell):
        items = [text_of(v) for v in x.a.flatten(order="F")]
        order = {}
        for k, t in enumerate(items):
            if t not in order or last:
                order[t] = k
        keys = list(order) if stable else sorted(order)
        res = cell_of([Char.of(t) for t in keys], (1, len(keys)) if x.a.shape[0] == 1 else (len(keys), 1))
        pos = {t: k for k, t in enumerate(keys)}
        return (res, num(np.array([order[t] + 1 for t in keys], dtype=float).reshape(-1, 1)),
                num(np.array([pos[t] + 1 for t in items], dtype=float).reshape(-1, 1)))
    arr = numeric(x)
    if rows:
        flat = [tuple(r) for r in arr]
    else:
        flat = list(arr.flatten(order="F"))
    first = {}
    for k, v in enumerate(flat):
        if v not in first or last:
            first[v] = k
    keys = list(first) if stable else sorted(first, key=lambda t: (np.isnan(t) if not rows else False, t))
    index = {v: k for k, v in enumerate(keys)}
    i_out = np.array([first[v] + 1 for v in keys], dtype=float)
    j_out = np.array([index[v] + 1 for v in flat], dtype=float)
    if rows:
        u = np.array(keys, dtype=float).reshape(len(keys), arr.shape[1])
        i_out, j_out = i_out.reshape(-1, 1), j_out.reshape(-1, 1)
    else:
        u = np.array(keys, dtype=arr.dtype)
        as_row = arr.shape[0] == 1 and arr.ndim == 2
        u = u.reshape((1, -1) if as_row else (-1, 1))
        i_out, j_out = i_out.reshape(-1, 1), j_out.reshape(-1, 1)
    u = Char(u) if isinstance(x, Char) else u
    if is_int(arr):
        u = u.view(type(arr))
    return u, num(i_out), num(j_out)
