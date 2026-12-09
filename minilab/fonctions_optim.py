"""Optimisation, options et fichiers (1.3.0) : optimset, optimget, odeset, fminunc, fsolve, lsqcurvefit,
linprog, sqrtm, logm, copyfile, movefile, rmdir. Uniquement des modules déjà livrés (numpy, scipy)."""
import os
import shutil

import numpy as np

from .analyse import MError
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
