"""Probabilités et statistiques : valeurs connues, erreurs claires, aucune valeur silencieusement fausse."""
import os
import sys
import tempfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.environ.setdefault("MINILAB_DATA", tempfile.mkdtemp())
os.environ["MINILAB_SANS_FENETRE"] = "1"
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402
from minilab.interpreteur import Interpreter  # noqa: E402

problemes = []


def lancer(code):
    out = []
    it = Interpreter(write=out.append, read=lambda p: "o")
    it.cwd = tempfile.mkdtemp()
    it.on_clc = lambda: None
    try:
        it.run(code)
        it.figures.render()
        it.figures.close("all")
    except Exception as e:
        return "ERREUR " + str(getattr(e, "message", e))
    return "".join(out)


def val(code, attendu, tol=1e-6, nom=None):
    s = lancer(code + "; fprintf('%.10g ', ans)" if "ans" in code else code)
    try:
        got = np.array([float(x) for x in s.split()])
    except ValueError:
        problemes.append(f"{nom or code} : sortie inattendue {s!r}")
        return
    if got.size != np.size(attendu) or not np.allclose(got, attendu, atol=tol, rtol=tol, equal_nan=True):
        problemes.append(f"{nom or code} : {got} au lieu de {attendu}")


def f(expr):
    return f"fprintf('%.10g ', {expr})"


# valeurs de référence connues (tables et calcul à la main)
val(f("normcdf(1.96)"), 0.9750021049)
val(f("norminv(0.975)"), 1.959963985)
val(f("normpdf(0)"), 1 / np.sqrt(2 * np.pi))
val(f("normcdf(5, 3, 2)"), 0.8413447461)
val(f("binopdf(3, 10, 0.5)"), 120 / 1024)
val(f("poisscdf(2, 3)"), np.exp(-3) * (1 + 3 + 4.5))
val(f("tinv(0.975, 10)"), 2.228138852)
val(f("chi2cdf(3.84, 1)"), 0.9499565)
val(f("normcdf([0 1; 2 3], 1, 2)"), stats.norm.cdf(np.array([[0, 1], [2, 3]]).flatten("F"), 1, 2))

# cas limites : NaN comme MATLAB, jamais d'erreur Python
val(f("normpdf(1, 0, -1)"), np.nan)
val(f("norminv(1.5)"), np.nan)
val(f("norminv([0 1])"), [-np.inf, np.inf])
val(f("binopdf(1.5, 3, 0.5)"), 0.0)
val(f("binopdf(1, 3, 2)"), np.nan)
val(f("tinv(0.5, 0)"), np.nan)

# ttest : statistique calculée à la main, p-value par un chemin indépendant
x = np.array([5.1, 4.9, 5.6, 5.8, 6.1, 5.3])
t_main = (x.mean() - 5) / (x.std(ddof=1) / np.sqrt(x.size))
r = stats.ttest_1samp(x, 5)
val("[h,p,ci,s] = ttest([5.1 4.9 5.6 5.8 6.1 5.3], 5); fprintf('%.10g ', s.tstat, s.df, p, h, ci(1) < 5.45, ci(2) > 5.45)",
    [t_main, 5, r.pvalue, 0, 1, 1], nom="ttest")
val("[h,p] = ttest([1 2 3 4 5 6]*10, 0, 'Alpha', 0.5); fprintf('%d ', h)", [1], nom="ttest alpha")
y = np.array([3, 4, 5, 6, 9.0]); x2 = np.array([1, 2, 3, 4, 5.0])
val("[h,p,ci,s] = ttest2([1 2 3 4 5], [3 4 5 6 9]); fprintf('%.10g ', p, s.df, ci(1) < -1, ci(2) > -1)",
    [stats.ttest_ind(x2, y).pvalue, 8, 1, 1], nom="ttest2")
val("p = anova1([1 2 3; 2 3 4; 5 6 7; 1 3 5]); fprintf('%.10g ', p)",
    [stats.f_oneway([1, 2, 5, 1], [2, 3, 6, 3], [3, 4, 7, 5]).pvalue], nom="anova1 colonnes")
val("p = anova1([1 2 5 1 2 3 6 3 3 4 7 5], [1 1 1 1 2 2 2 2 3 3 3 3]); fprintf('%.10g ', p)",
    [stats.f_oneway([1, 2, 5, 1], [2, 3, 6, 3], [3, 4, 7, 5]).pvalue], nom="anova1 groupes")
if "ERREUR" in lancer("boxplot([1 2 3 9; 2 3 4 5])") or "ERREUR" in lancer("boxplot([1 2 3 4 100])"):
    problemes.append("boxplot échoue")

# erreurs : toujours un message clair, nommant la fonction
for code, mot in [("normcdf()", "normcdf"), ("ttest([4 4 4])", "identiques"), ("ttest(5)", "au moins 2"),
                  ("ttest([1 2 3], 0, 'Foo', 1)", "inconnue"), ("ttest2([1 2 3])", "ttest2"),
                  ("anova1([1 2 3])", "plus de valeurs"), ("anova1([1 2 3]')", "2 groupes"), ("normcdf([1 2], [1 2 3])", "même taille"),
                  ("anova1([1 2 3 4], [1 1 2])", "un nom de groupe"),
                  ("normcdf('a')", "nombres"), ("normcdf(1+2i)", "réels"), ("ttest([1 2; 3 4])", "vecteur"),
                  ("normcdf([1 2 3], [1; 2])", "même taille"), ("boxplot([])", "aucune valeur"), ("ttest({1,2})", "nombres")]:
    s = lancer(code)
    if not (s.startswith("ERREUR") and mot in s):
        problemes.append(f"{code} : message attendu contenant « {mot} », reçu {s!r}")

print("\n".join(problemes) or "statistiques : tout est bon")
sys.exit(1 if problemes else 0)
