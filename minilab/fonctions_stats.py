"""Probabilités et statistiques (1.3.3) : lois usuelles, tests t, ANOVA, boîte à moustaches. Utilise scipy.special : scipy.stats n'est pas embarqué dans les installateurs déjà distribués."""
import numpy as np
from .paresseux import special

from .analyse import MError
from .valeurs import Char, Cell, Struct, num, numeric, scalar, text_of
from .fonctions import builtin
from .fonctions_plus import bool_


def _need(name, a, k, usage):
    if len(a) < k:
        raise MError(f"{name} : il manque des arguments. Syntaxe : {usage}")


def _reel(name, v):
    """Tableau de réels ; refuse texte, cellules et complexes au lieu de les convertir en silence."""
    if isinstance(v, (Char, Cell, Struct)):
        raise MError(f"{name} : les arguments doivent être des nombres.")
    x = numeric(v)
    if np.iscomplexobj(x):
        raise MError(f"{name} : les arguments doivent être réels (pas de nombre complexe).")
    return np.asarray(x, dtype=float)


def _vals(name, a, k):
    """Premiers k arguments en tableaux de réels : même taille, ou scalaires (comme MATLAB)."""
    xs = [_reel(name, v) for v in a[:k]]
    big = next((x.shape for x in xs if x.size != 1), ())
    if any(x.size != 1 and x.shape != big for x in xs):
        raise MError(f"{name} : les arguments doivent avoir la même taille (ou être des scalaires).")
    return np.broadcast_arrays(*xs)


def _loi(name, usage, nreq, defauts, fn):
    """Déclare une fonction de loi : arguments facultatifs remplacés par les valeurs par défaut."""
    @builtin(name, usage)
    def _f(it, a, n):
        _need(name, a, nreq, usage)
        if len(a) > nreq + len(defauts):
            raise MError(f"{name} : trop d'arguments. Syntaxe : {usage}")
        args = list(a) + [num(np.array(d)) for d in defauts[len(a) - nreq:]]
        vs = _vals(name, args, len(args))
        with np.errstate(all="ignore"):
            return num(np.asarray(fn(*vs), dtype=float))
    return _f


def _entier(x):
    return np.where(x == np.floor(x), x, np.nan)


_loi("normpdf", "y = normpdf(x, mu, sigma)", 1, (0.0, 1.0), lambda x, m, s: np.where(s > 0, np.exp(-0.5 * ((x - m) / s) ** 2) / (s * np.sqrt(2 * np.pi)), np.nan))
_loi("normcdf", "p = normcdf(x, mu, sigma)", 1, (0.0, 1.0), lambda x, m, s: np.where(s > 0, special.ndtr((x - m) / s), np.nan))
_loi("norminv", "x = norminv(p, mu, sigma)", 1, (0.0, 1.0), lambda p, m, s: np.where((s > 0) & (p >= 0) & (p <= 1), m + s * special.ndtri(p), np.nan))
_loi("tinv", "t = tinv(p, nu)", 2, (), lambda p, v: np.where((v > 0) & (p >= 0) & (p <= 1), np.where(p == 0, -np.inf, np.where(p == 1, np.inf, special.stdtrit(v, p))), np.nan))
_loi("chi2cdf", "p = chi2cdf(x, nu)", 2, (), lambda x, v: np.where(v > 0, special.chdtr(v, np.maximum(x, 0)), np.nan))
_loi("poisscdf", "p = poisscdf(x, lambda)", 2, (), lambda x, l: np.where(l >= 0, np.where(x < 0, 0.0, special.pdtr(np.floor(np.maximum(x, 0)), l)), np.nan))


def pmf_binomiale(x, n, p):
    with np.errstate(all="ignore"):
        k = np.clip(x, 0, n)
        y = np.exp(special.gammaln(n + 1) - special.gammaln(k + 1) - special.gammaln(n - k + 1) + special.xlogy(k, p) + special.xlog1py(n - k, -p))
    return np.where((x >= 0) & (x <= n) & (x == np.floor(x)), y, 0.0)


@builtin("binopdf", "y = binopdf(x, n, p)")
def _binopdf(it, a, n):
    _need("binopdf", a, 3, "y = binopdf(x, n, p)")
    x, nn, p = _vals("binopdf", a, 3)
    ok = (nn >= 0) & (nn == np.floor(nn)) & (p >= 0) & (p <= 1)
    y = pmf_binomiale(x, np.where(ok, nn, 0), np.where(ok, p, 0))     # MATLAB : 0 si x n'est pas entier
    return num(np.where(ok, y, np.nan))


def _alpha(name, extra):
    alpha = 0.05
    if len(extra) % 2:
        raise MError(f"{name} : les options vont par paires, par exemple 'Alpha', 0.01.")
    for k in range(0, len(extra), 2):
        opt = text_of(extra[k]).lower() if isinstance(extra[k], Char) else ""
        if opt == "alpha":
            alpha = scalar(extra[k + 1])
            if not 0 < alpha < 1:
                raise MError(f"{name} : Alpha doit être strictement entre 0 et 1.")
        elif opt == "tail":
            if text_of(extra[k + 1]).lower() != "both":
                raise MError(f"{name} : seul 'Tail', 'both' (test bilatéral) est disponible dans MiniLab.")
        else:
            raise MError(f"{name} : option inconnue « {opt or '?'} ». Option disponible : 'Alpha'.")
    return alpha


def _echantillon(name, v):
    x = _reel(name, v)
    if x.ndim > 1 and 1 not in x.shape:
        raise MError(f"{name} : x doit être un vecteur (MiniLab ne teste pas une matrice colonne par colonne).")
    x = x.flatten()
    x = x[~np.isnan(x)]
    if x.size < 2:
        raise MError(f"{name} : il faut au moins 2 valeurs (hors NaN) par échantillon.")
    return x


def _sortie_test(it, n, h, p, ci, tstat, df, sd):
    st = Struct({"tstat": num(np.array(tstat)), "df": num(np.array(df)), "sd": num(np.array(sd))})
    return [bool_(bool(h)), num(np.array(p)), num(np.array(ci).reshape(2, 1)), st][:max(n, 1)]


@builtin("ttest", "[h, p, ci, stats] = ttest(x, m)")
def _ttest(it, a, n):
    _need("ttest", a, 1, "[h, p, ci, stats] = ttest(x, m)")
    x = _echantillon("ttest", a[0])
    rest = list(a[1:])
    m = 0.0
    if rest and not isinstance(rest[0], Char):
        m, rest = scalar(rest[0]), rest[1:]
    alpha = _alpha("ttest", rest)
    nn = x.size
    sd = x.std(ddof=1)
    if sd == 0:
        raise MError("ttest : toutes les valeurs sont identiques, le test n'a pas de sens (écart type nul).")
    se = sd / np.sqrt(nn)
    t = (x.mean() - m) / se
    p = 2 * special.stdtr(nn - 1, -abs(t))
    q = special.stdtrit(nn - 1, 1 - alpha / 2)
    return _sortie_test(it, n, p < alpha, p, [x.mean() - q * se, x.mean() + q * se], t, nn - 1, sd)


@builtin("ttest2", "[h, p, ci, stats] = ttest2(x, y)")
def _ttest2(it, a, n):
    _need("ttest2", a, 2, "[h, p, ci, stats] = ttest2(x, y)")
    x, y = _echantillon("ttest2", a[0]), _echantillon("ttest2", a[1])
    alpha = _alpha("ttest2", list(a[2:]))
    nx, ny = x.size, y.size
    df = nx + ny - 2                                     # variances supposées égales, comme MATLAB par défaut
    sp = np.sqrt(((nx - 1) * x.var(ddof=1) + (ny - 1) * y.var(ddof=1)) / df)
    if sp == 0:
        raise MError("ttest2 : toutes les valeurs sont identiques, le test n'a pas de sens (écart type nul).")
    se = sp * np.sqrt(1 / nx + 1 / ny)
    d = x.mean() - y.mean()
    t = d / se
    p = 2 * special.stdtr(df, -abs(t))
    q = special.stdtrit(df, 1 - alpha / 2)
    return _sortie_test(it, n, p < alpha, p, [d - q * se, d + q * se], t, df, sp)


@builtin("anova1", "p = anova1(y)")
def _anova1(it, a, n):
    _need("anova1", a, 1, "p = anova1(y)  ou  p = anova1(y, groupes)")
    y = _reel("anova1", a[0])
    if len(a) >= 2 and not (isinstance(a[1], Char) and text_of(a[1]).lower() in ("on", "off")):
        g = a[1]
        labels = [text_of(v) for v in g.a.flatten(order="F")] if isinstance(g, Cell) else \
            [str(v) for v in np.asarray(numeric(g)).flatten()]
        y = y.flatten()
        if len(labels) != y.size:
            raise MError("anova1 : il faut un nom de groupe par valeur (y et groupes de même longueur).")
        par = {}
        for v, l in zip(y, labels):
            par.setdefault(l, []).append(v)
        groups = [np.array(g) for g in par.values()]
    else:
        if y.ndim != 2:
            raise MError("anova1 : y doit être une matrice dont chaque colonne est un groupe.")
        groups = [y[:, j][~np.isnan(y[:, j])] for j in range(y.shape[1])]
    if len(groups) < 2 or any(g.size == 0 for g in groups):
        raise MError("anova1 : il faut au moins 2 groupes non vides.")
    if sum(g.size for g in groups) - len(groups) < 1:
        raise MError("anova1 : il faut plus de valeurs que de groupes.")
    tout = np.concatenate(groups)
    entre = sum(g.size * (g.mean() - tout.mean()) ** 2 for g in groups)
    dedans = sum(((g - g.mean()) ** 2).sum() for g in groups)
    d1, d2 = len(groups) - 1, tout.size - len(groups)
    with np.errstate(all="ignore"):
        p = special.fdtrc(d1, d2, (entre / d1) / (dedans / d2))
    return num(np.array(p))


@builtin("boxplot", "boxplot(x)")
def _boxplot(it, a, n):
    _need("boxplot", a, 1, "boxplot(x)  (un vecteur, ou une matrice : une boîte par colonne)")
    x = _reel("boxplot", a[0])
    if x.size == 0:
        raise MError("boxplot : il n'y a aucune valeur à tracer.")
    cols = [x.flatten()] if x.ndim < 2 or 1 in x.shape else [x[:, j] for j in range(x.shape[1])]
    cols = [c[~np.isnan(c)] for c in cols]
    ax = it.figures.axes(fresh=True)
    ax.boxplot(cols, widths=0.55, patch_artist=True, medianprops={"color": "#1c2330", "linewidth": 2},
               boxprops={"facecolor": "#cfe2f9", "edgecolor": "#257de0", "linewidth": 1.6},
               whiskerprops={"color": "#257de0", "linewidth": 1.4}, capprops={"color": "#257de0", "linewidth": 1.4},
               flierprops={"marker": "o", "markerfacecolor": "none", "markeredgecolor": "#f47230", "markersize": 6})
