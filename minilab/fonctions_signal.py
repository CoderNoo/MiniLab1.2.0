"""Signal et automatique (1.3.4) : fonctions de transfert, réponses, Bode, filtres, fenêtres, spectres, pics.
numpy seulement (et scipy.linalg pour l'exponentielle de matrice) : fonctionne sur les copies déjà installées."""
import numpy as np
from .paresseux import linalg, special

from .analyse import MError
from .valeurs import Cell, Lti, Struct, num, numeric, scalar, text_of, Char
from .fonctions import BUILTINS, builtin, limit
from .fonctions_compat import need, mat


def vec(v):
    x = np.asarray(numeric(v))
    if x.size and min(x.shape) > 1:
        raise MError("Un vecteur est attendu, pas une matrice.")
    x = x.flatten()
    return x.astype(complex if np.iscomplexobj(x) else float)


def col(x):
    return mat(np.asarray(x).reshape((-1, 1)))


def row(x):
    return mat(np.asarray(x).reshape((1, -1)))


def like(model, x):
    """Même orientation que le signal d'origine."""
    a = numeric(model)
    return col(x) if a.shape[1] == 1 and a.shape[0] > 1 else row(x)


# ------------------------------------------------------------------ fonctions de transfert
def make(n, d, dt=0.0):
    n, d = np.atleast_1d(np.asarray(n, dtype=float)), np.atleast_1d(np.asarray(d, dtype=float))
    n, d = np.trim_zeros(n, "f"), np.trim_zeros(d, "f")
    if d.size == 0:
        raise MError("tf : le dénominateur est nul.")
    if n.size == 0:
        n = np.zeros(1)
    limit(n.size, 1), limit(d.size, 1)
    if d.size > 60 or n.size > 60:
        raise MError("tf : ordre trop grand (59 au plus).")
    return Lti(n / d[0], d / d[0], float(dt))


def system(v, what="Le système"):
    if isinstance(v, Lti):
        return v
    x = numeric(v)
    if x.size != 1:
        raise MError(f"{what} doit être une fonction de transfert (voir « help tf »).")
    return make(x.flatten(), [1])


def combine(a, b, dt_only=False):
    if a.dt != b.dt and not (a.num.size <= 1 and a.den.size == 1) and not (b.num.size <= 1 and b.den.size == 1):
        raise MError("Les deux systèmes n'ont pas la même période d'échantillonnage.")
    return a.dt or b.dt


def operation(op, x, y):
    if op in ("^", ".^"):
        g, k = system(x), scalar(y, "L'exposant")
        if k != int(k) or abs(k) > 30:
            raise MError("Une fonction de transfert s'élève seulement à une puissance entière (30 au plus).")
        n, d = np.ones(1), np.ones(1)
        for _ in range(abs(int(k))):
            n, d = np.convolve(n, g.num), np.convolve(d, g.den)
        return make(n, d, g.dt) if k >= 0 else make(d, n, g.dt)
    a, b = system(x), system(y)
    dt = combine(a, b)
    if op in ("+", "-"):
        n = np.polyadd(np.convolve(a.num, b.den), (-1 if op == "-" else 1) * np.convolve(b.num, a.den))
        d = np.convolve(a.den, b.den)
        if np.array_equal(a.den, b.den):                      # même dénominateur : on ne le met pas au carré
            n, d = np.polyadd(a.num, (-1 if op == "-" else 1) * b.num), a.den
        return make(n, d, dt)
    if op in ("*", ".*"):
        return make(np.convolve(a.num, b.num), np.convolve(a.den, b.den), dt)
    if op in ("/", "./"):
        return make(np.convolve(a.num, b.den), np.convolve(a.den, b.num), dt)
    raise MError(f"« {op} » n'existe pas pour les fonctions de transfert.")


@builtin("tf", "G = tf(num, den, Ts)", "Fonction de transfert ; s = tf('s') permet d'écrire les formules")
def _tf(it, a, n):
    need("tf", a, 1)
    if isinstance(a[0], Lti):
        return a[0]
    if isinstance(a[0], Char):
        var = text_of(a[0])
        if var not in ("s", "z"):
            raise MError("tf : utilisez tf('s') ou tf('z', Ts).")
        dt = scalar(a[1], "Ts") if len(a) > 1 else (-1.0 if var == "z" else 0.0)
        return make([1, 0], [1], abs(dt) if var == "z" else 0.0)
    need("tf", a, 2)
    return make(vec(a[0]), vec(a[1]), scalar(a[2], "Ts") if len(a) > 2 else 0.0)


@builtin("zpk", "G = zpk(zeros, poles, gain)", "Système donné par ses zéros, ses pôles et son gain")
def _zpk(it, a, n):
    need("zpk", a, 3)
    num_, den = np.poly(vec(a[0])) if numeric(a[0]).size else np.ones(1), np.poly(vec(a[1])) if numeric(a[1]).size else np.ones(1)
    return make(np.real(scalar(a[2]) * num_), np.real(den), scalar(a[3]) if len(a) > 3 else 0.0)


@builtin("tfdata", "[num, den] = tfdata(G, 'v')", "Numérateur et dénominateur d'un système")
def _tfdata(it, a, n):
    need("tfdata", a, 1)
    g = system(a[0])
    pad = np.concatenate([np.zeros(max(0, g.den.size - g.num.size)), g.num])
    out = [row(pad), row(g.den)]
    if len(a) == 1:
        out = [Cell(np.array([[v]], dtype=object)) for v in out]
    return tuple(out[:max(n, 1)])


@builtin("tf2zp", "[z, p, k] = tf2zp(num, den)", "Zéros, pôles et gain")
def _tf2zp(it, a, n):
    need("tf2zp", a, 2)
    g = make(vec(a[0]), vec(a[1]))
    return tuple([col(np.roots(g.num)), col(np.roots(g.den)), mat(float(g.num[0]))][:max(n, 1)])


@builtin("zp2tf", "[num, den] = zp2tf(z, p, k)", "Polynômes à partir des zéros et des pôles")
def _zp2tf(it, a, n):
    need("zp2tf", a, 3)
    den = np.poly(vec(a[1]))
    top = scalar(a[2]) * np.atleast_1d(np.poly(vec(a[0])))
    top = np.concatenate([np.zeros(max(0, den.size - top.size)), top])
    return tuple([row(np.real(top)), row(np.real(den))][:max(n, 1)])


@builtin("pole", "p = pole(G)", "Pôles d'un système")
def _pole(it, a, n):
    need("pole", a, 1)
    return col(np.roots(system(a[0]).den))


@builtin("zero", "z = zero(G)", "Zéros d'un système")
def _zero(it, a, n):
    need("zero", a, 1)
    return col(np.roots(system(a[0]).num))


@builtin("dcgain", "k = dcgain(G)", "Gain statique")
def _dcgain(it, a, n):
    need("dcgain", a, 1)
    g = system(a[0])
    at = 1.0 if g.dt else 0.0
    d, top = np.polyval(g.den, at), np.polyval(g.num, at)
    return mat(float(top / d) if d != 0 else np.copysign(np.inf, top or 1.0))


@builtin("isstable", "isstable(G)", "Vrai si le système est stable")
def _isstable(it, a, n):
    need("isstable", a, 1)
    g = system(a[0])
    p = np.roots(g.den)
    return num(np.array(bool(np.all(np.abs(p) < 1 - 1e-10) if g.dt else np.all(p.real < -1e-10))))


@builtin("damp", "[wn, zeta, p] = damp(G)", "Pulsations propres et amortissements")
def _damp(it, a, n):
    need("damp", a, 1)
    g = system(a[0])
    p = np.roots(g.den)
    s = np.log(p.astype(complex)) / g.dt if g.dt else p.astype(complex)
    wn = np.abs(s)
    zeta = np.divide(-s.real, wn, out=np.ones_like(wn), where=wn != 0)
    order = np.argsort(wn, kind="stable")
    return tuple([col(wn[order]), col(zeta[order]), col(p[order])][:max(n, 1)])


@builtin("series", "G = series(G1, G2)", "Deux systèmes à la suite")
def _series(it, a, n):
    need("series", a, 2)
    return operation("*", a[0], a[1])


@builtin("parallel", "G = parallel(G1, G2)", "Deux systèmes en parallèle")
def _parallel(it, a, n):
    need("parallel", a, 2)
    return operation("+", a[0], a[1])


@builtin("feedback", "T = feedback(G, H, signe)", "Boucle fermée (retour négatif par défaut)")
def _feedback(it, a, n):
    need("feedback", a, 2)
    g, h = system(a[0]), system(a[1])
    sign = scalar(a[2], "Le signe") if len(a) > 2 else -1
    top = np.convolve(g.num, h.den)
    bottom = np.polyadd(np.convolve(g.den, h.den), (-1 if sign > 0 else 1) * np.convolve(g.num, h.num))
    return make(top, bottom, combine(g, h))


# ------------------------------------------------------------------ réponses dans le temps
def state_space(g):
    """Forme compagne : A, B, C, D."""
    n = g.den.size - 1
    if g.num.size > g.den.size:
        raise MError("Simulation impossible : le numérateur est de degré plus grand que le dénominateur.")
    top = np.concatenate([np.zeros(g.den.size - g.num.size), g.num])
    D = top[0]
    A = np.zeros((n, n))
    if n:
        A[0] = -g.den[1:]
        A[1:, :-1] = np.eye(n - 1)
    B = np.zeros(n)
    if n:
        B[0] = 1
    return A, B, top[1:] - D * g.den[1:], D


def simulate(g, u, t, hold="foh"):
    """Sortie pour l'entrée u aux instants t régulièrement espacés (discrétisation exacte)."""
    A, B, C, D = state_space(g)
    n = A.shape[0]
    limit(u.size, n + 1)
    y = D * u
    if not n:
        return y
    if g.dt:
        F, G0, G1 = A, B, np.zeros(n)
    else:
        h = t[1] - t[0]
        M = np.zeros((n + 2, n + 2))
        M[:n, :n], M[:n, n], M[n, n + 1] = A * h, B * h, 1
        E = linalg.expm(M)
        F, G0 = E[:n, :n], E[:n, n]
        G1 = E[:n, n + 1] if hold == "foh" else np.zeros(n)
    x = np.zeros(n)
    with np.errstate(all="ignore"):
        for k in range(u.size):
            y[k] += C @ x
            if k + 1 < u.size:
                x = F @ x + G0 * u[k] + G1 * (u[k + 1] - u[k])
    return y


def time_vector(g, args):
    if args and numeric(args[0]).size > 1:
        t = vec(args[0]).real
        steps = np.diff(t)
        if np.any(steps <= 0) or np.ptp(steps) > 1e-6 * steps.mean():
            raise MError("Les instants doivent être croissants et régulièrement espacés.")
        return t
    if g.dt:
        end = scalar(args[0]) if args else 100 * g.dt
        return np.arange(0, end + g.dt / 2, g.dt)
    p = np.roots(g.den)
    rates = np.abs(p.real[np.abs(p.real) > 1e-9])
    end = scalar(args[0], "La durée") if args else float(np.clip(6 / rates.min() if rates.size else 10, 1e-3, 1e4))
    fast = np.abs(p).max() if p.size else 0
    points = int(np.clip(end * fast * 8, 200, 4000))
    return np.linspace(0, end, points + 1)


def curves(it, x, series, title, xlabel="Temps (s)", ylabel="Amplitude", stairs=False):
    ax = it.figures.axes(fresh=True)
    for y in series:
        (ax.step(x, y, where="post") if stairs else ax.plot(x, y))
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True)


def response(it, a, n, name, title, run):
    need(name, a, 1)
    g = system(a[0])
    t = time_vector(g, a[1:2])
    y = run(g, t)
    if n == 0:
        curves(it, t, [y], title, stairs=bool(g.dt))
        return None
    return tuple([col(y), col(t)][:max(n, 1)])


@builtin("step", "[y, t] = step(G, tfin)", "Réponse à un échelon")
def _step(it, a, n):
    return response(it, a, n, "step", "Réponse à un échelon", lambda g, t: simulate(g, np.ones(t.size), t, "zoh"))


@builtin("impulse", "[y, t] = impulse(G, tfin)", "Réponse impulsionnelle")
def _impulse(it, a, n):
    def run(g, t):
        if g.dt:
            u = np.zeros(t.size)
            u[0] = 1 / g.dt
            return simulate(g, u, t)
        A, B, C, _ = state_space(g)
        if not A.size:
            return np.zeros(t.size)
        F, x, y = linalg.expm(A * (t[1] - t[0])), B.copy(), np.zeros(t.size)
        with np.errstate(all="ignore"):
            for k in range(t.size):
                y[k], x = C @ x, F @ x
        return y
    return response(it, a, n, "impulse", "Réponse impulsionnelle", run)


@builtin("lsim", "[y, t] = lsim(G, u, t)", "Réponse à une entrée quelconque")
def _lsim(it, a, n):
    need("lsim", a, 3)
    g, u = system(a[0]), vec(a[1]).real
    t = time_vector(g, a[2:3])
    if u.size != t.size:
        raise MError("lsim : u et t doivent avoir la même taille.")
    y = simulate(g, u, t)
    if n == 0:
        curves(it, t, [u, y], "Entrée et sortie", stairs=bool(g.dt))
        return None
    return tuple([col(y), col(t)][:max(n, 1)])


@builtin("stepinfo", "S = stepinfo(G)", "Temps de montée, d'établissement et dépassement")
def _stepinfo(it, a, n):
    need("stepinfo", a, 1)
    g = system(a[0])
    if not np.all(np.abs(np.roots(g.den)) < 1 if g.dt else np.roots(g.den).real < 0):
        raise MError("stepinfo : le système n'est pas stable.")
    t = time_vector(g, [])
    t = np.linspace(0, t[-1] * 1.5, 20001) if not g.dt else t
    y = simulate(g, np.ones(t.size), t, "zoh")
    final = float(np.polyval(g.num, 1.0 if g.dt else 0.0) / np.polyval(g.den, 1.0 if g.dt else 0.0))
    if final == 0:
        raise MError("stepinfo : la valeur finale est nulle.")
    z = y / final
    first = lambda level: float(np.interp(level, np.maximum.accumulate(z), t))
    outside = np.nonzero(np.abs(z - 1) > 0.02)[0]
    k = int(np.argmax(z))
    over = max(0.0, (z[k] - 1) * 100)
    values = {"RiseTime": first(0.9) - first(0.1), "SettlingTime": float(t[min(outside[-1] + 1, t.size - 1)]) if outside.size else 0.0,
              "Overshoot": over, "Peak": float(np.max(np.abs(y))), "PeakTime": float(t[int(np.argmax(np.abs(y)))])}
    return Struct({k: mat(v) for k, v in values.items()})


# ------------------------------------------------------------------ réponses en fréquence
def evaluate(g, w):
    point = np.exp(1j * w * g.dt) if g.dt else 1j * w
    with np.errstate(all="ignore"):
        return np.polyval(g.num, point) / np.polyval(g.den, point)


def frequencies(g, points=600):
    marks = np.abs(np.concatenate([np.roots(g.num), np.roots(g.den)]))
    if g.dt:
        return np.logspace(np.log10(np.pi / g.dt) - 4, np.log10(np.pi / g.dt), points)
    marks = marks[marks > 1e-8]
    low = np.floor(np.log10(marks.min())) - 2 if marks.size else -2
    high = np.ceil(np.log10(marks.max())) + 2 if marks.size else 2
    return np.logspace(low, high, points)


def bode_data(g, w):
    h = evaluate(g, w)
    phase = np.degrees(np.unwrap(np.angle(h)))
    # la phase de départ suit les intégrateurs et le signe du gain, comme Matlab
    zeros_at = lambda c: c.size - np.trim_zeros(c, "b").size
    if not g.dt and phase.size:
        low_gain = np.trim_zeros(g.num, "b")[-1] / np.trim_zeros(g.den, "b")[-1] if np.any(g.num) else 1
        expected = 90 * (zeros_at(g.num) - zeros_at(g.den)) - (180 if low_gain < 0 else 0)
        phase += 360 * np.round((expected - phase[0]) / 360)
    return np.abs(h), phase


@builtin("bode", "[mag, phase, w] = bode(G, w)", "Diagramme de Bode")
def _bode(it, a, n):
    need("bode", a, 1)
    g = system(a[0])
    w = vec(a[1]).real if len(a) > 1 else frequencies(g)
    mag, phase = bode_data(g, w)
    if n:
        return tuple([col(mag), col(phase), col(w)][:max(n, 1)])
    fig = it.figures.axes(fresh=True).figure
    fig.clear()
    top, bottom = fig.subplots(2, 1, sharex=True)
    with np.errstate(all="ignore"):
        top.semilogx(w, 20 * np.log10(mag))
    bottom.semilogx(w, phase)
    top.set_title("Diagramme de Bode")
    top.set_ylabel("Gain (dB)")
    bottom.set_ylabel("Phase (°)")
    bottom.set_xlabel("Pulsation (rad/s)")
    for ax in (top, bottom):
        ax.grid(True, which="both")


@builtin("nyquist", "[re, im, w] = nyquist(G, w)", "Diagramme de Nyquist")
def _nyquist(it, a, n):
    need("nyquist", a, 1)
    g = system(a[0])
    w = vec(a[1]).real if len(a) > 1 else frequencies(g, 1500)
    h = evaluate(g, w)
    if n:
        return tuple([col(h.real), col(h.imag), col(w)][:max(n, 1)])
    curves(it, h.real, [h.imag], "Diagramme de Nyquist", "Partie réelle", "Partie imaginaire")
    ax = it.figures.axes()
    ax.plot(h.real, -h.imag, "--", color=ax.lines[-1].get_color())
    ax.plot([-1], [0], "r+", markersize=10)


def crossings(f, w):
    values = f(w)
    out = []
    for k in np.nonzero(np.diff(np.sign(values)) != 0)[0]:
        lo, hi = w[k], w[k + 1]
        for _ in range(80):
            mid = np.sqrt(lo * hi)
            if np.sign(f(np.array([mid]))[0]) == np.sign(values[k]):
                lo = mid
            else:
                hi = mid
        out.append(np.sqrt(lo * hi))
    return out


@builtin("margin", "[Gm, Pm, Wcg, Wcp] = margin(G)", "Marges de gain et de phase")
def _margin(it, a, n):
    need("margin", a, 1)
    g = system(a[0])
    w = frequencies(g, 4000)
    gm, wcg, pm, wcp = np.inf, np.nan, np.inf, np.nan
    for x in crossings(lambda v: evaluate(g, v).imag, w):          # phase à -180° : réponse réelle négative
        h = evaluate(g, np.array([x]))[0]
        if h.real < 0 and abs(h.imag) < 1e-6 * (1 + abs(h)):
            value = 1 / abs(h)
            if not np.isfinite(gm) or abs(np.log(value)) < abs(np.log(gm)):
                gm, wcg = float(value), float(x)
    for x in crossings(lambda v: np.abs(evaluate(g, v)) - 1, w):   # gain à 0 dB
        value = float(np.degrees(np.angle(-evaluate(g, np.array([x]))[0])))
        if abs(value) < abs(pm):
            pm, wcp = value, float(x)
    return tuple([mat(gm), mat(pm), mat(wcg), mat(wcp)][:max(n, 1)])


@builtin("freqs", "h = freqs(b, a, w)", "Réponse en fréquence d'un filtre analogique")
def _freqs(it, a, n):
    need("freqs", a, 3)
    w = vec(a[2]).real
    return like(a[2], evaluate(make(vec(a[0]), vec(a[1])), w))


def response_z(b, den, w):
    z = np.exp(-1j * w)
    with np.errstate(all="ignore"):
        return np.polyval(b[::-1], z) / np.polyval(den[::-1], z)


@builtin("freqz", "[h, w] = freqz(b, a, n, fs)", "Réponse en fréquence d'un filtre numérique")
def _freqz(it, a, n):
    need("freqz", a, 1)
    b, den = vec(a[0]), vec(a[1]) if len(a) > 1 else np.ones(1)
    fs = scalar(a[3], "fs") if len(a) > 3 else None
    if len(a) > 2 and numeric(a[2]).size > 1:
        w = vec(a[2]).real * (2 * np.pi / fs if fs else 1)
    else:
        points = int(scalar(a[2])) if len(a) > 2 and numeric(a[2]).size else 512
        limit(points, max(b.size, den.size))
        w = np.arange(points) * np.pi / points
    h = response_z(b, den, w)
    axis = w * fs / (2 * np.pi) if fs else w
    if n:
        return tuple([col(h), col(axis)][:max(n, 1)])
    fig = it.figures.axes(fresh=True).figure
    fig.clear()
    top, bottom = fig.subplots(2, 1, sharex=True)
    with np.errstate(all="ignore"):
        top.plot(axis, 20 * np.log10(np.abs(h)))
    bottom.plot(axis, np.degrees(np.unwrap(np.angle(h))))
    top.set_title("Réponse en fréquence")
    top.set_ylabel("Gain (dB)")
    bottom.set_ylabel("Phase (°)")
    bottom.set_xlabel("Fréquence (Hz)" if fs else "Pulsation (rad/échantillon)")
    top.grid(True)
    bottom.grid(True)


@builtin("impz", "[h, t] = impz(b, a, n)", "Réponse impulsionnelle d'un filtre numérique")
def _impz(it, a, n):
    need("impz", a, 1)
    b, den = vec(a[0]).real, vec(a[1]).real if len(a) > 1 else np.ones(1)
    size = int(scalar(a[2])) if len(a) > 2 else (b.size if den.size == 1 else 100)
    limit(size, max(b.size, den.size))
    x = np.zeros(size)
    x[0] = 1
    h = recursion(b, den, x, np.zeros(max(b.size, den.size) - 1))
    if n == 0:
        ax = it.figures.axes(fresh=True)
        ax.stem(np.arange(size), h)
        ax.set_title("Réponse impulsionnelle")
        ax.grid(True)
        return None
    return tuple([col(h), col(np.arange(size))][:max(n, 1)])


# ------------------------------------------------------------------ conception et application de filtres
def recursion(b, a, x, z):
    """Forme directe II transposée, avec état initial z."""
    if a.size == 0 or a[0] == 0:
        raise MError("Le premier coefficient de a ne doit pas être nul.")
    size = max(a.size, b.size)
    b, a = np.concatenate([b, np.zeros(size - b.size)]) / a[0], np.concatenate([a, np.zeros(size - a.size)]) / a[0]
    z = np.array(z, dtype=float)
    y = np.zeros(x.size)
    for k in range(x.size):
        y[k] = b[0] * x[k] + (z[0] if z.size else 0)
        if z.size:
            z = np.append(z[1:], 0) + b[1:] * x[k] - a[1:] * y[k]
    return y


@builtin("filtfilt", "y = filtfilt(b, a, x)", "Filtrage sans décalage (aller puis retour)")
def _filtfilt(it, a, n):
    need("filtfilt", a, 3)
    b, den, x = vec(a[0]).real, vec(a[1]).real, vec(a[2]).real
    size = max(b.size, den.size)
    edge = 3 * (size - 1)
    if x.size <= edge:
        raise MError(f"filtfilt : il faut plus de {edge} valeurs pour ce filtre.")
    if den.size == 0 or den[0] == 0:
        raise MError("filtfilt : a(1) ne doit pas être nul.")
    b, den = np.concatenate([b, np.zeros(size - b.size)]) / den[0], np.concatenate([den, np.zeros(size - den.size)]) / den[0]
    zi = np.zeros(0)
    if size > 1:
        M = np.eye(size - 1)
        M[:, 0] += den[1:]
        M[:-1, 1:] -= np.eye(size - 2)
        zi = np.linalg.solve(M, b[1:] - den[1:] * b[0])
    y = np.concatenate([2 * x[0] - x[edge:0:-1], x, 2 * x[-1] - x[-2:-edge - 2:-1]]) if edge else x
    for _ in range(2):
        y = recursion(b, den, y, zi * y[0])[::-1]
    return like(a[2], y[edge:y.size - edge or None])


def band_design(order, wn, kind, analog, ripple=None):
    """Butterworth (ripple=None) ou Chebyshev I : prototype analogique, transformation de bande, bilinéaire."""
    if order < 1 or order > 30 or order != int(order):
        raise MError("L'ordre du filtre doit être un entier de 1 à 30.")
    order = int(order)
    if np.any(wn <= 0) or (not analog and np.any(wn >= 1)):
        raise MError("La fréquence de coupure doit être entre 0 et 1 (1 = la moitié de la fréquence d'échantillonnage)."
                     if not analog else "La pulsation de coupure doit être positive.")
    k = np.arange(order)
    theta = np.pi * (2 * k + 1) / (2 * order)
    if ripple is None:
        poles = -np.sin(theta) + 1j * np.cos(theta)
        gain = 1.0
    else:
        eps = np.sqrt(10 ** (ripple / 10) - 1)
        mu = np.arcsinh(1 / eps) / order
        poles = -np.sinh(mu) * np.sin(theta) + 1j * np.cosh(mu) * np.cos(theta)
        gain = float(np.real(np.prod(-poles))) / (np.sqrt(1 + eps ** 2) if order % 2 == 0 else 1)
    zeros = np.zeros(0)
    warped = wn if analog else 4 * np.tan(np.pi * wn / 2)
    if kind in ("low", "high"):
        if wn.size != 1:
            raise MError("Un filtre passe-bas ou passe-haut a une seule fréquence de coupure.")
        w0 = warped[0]
        if kind == "low":
            poles, gain = poles * w0, gain * w0 ** order
        else:
            gain = gain * float(np.real(1 / np.prod(-poles)))
            poles, zeros = w0 / poles, np.zeros(order)
    else:
        if wn.size != 2 or wn[0] >= wn[1]:
            raise MError("Une bande demande deux fréquences croissantes [w1 w2].")
        w0, bw = np.sqrt(warped[0] * warped[1]), warped[1] - warped[0]
        if kind == "bandpass":
            half = poles * bw / 2
            gain = gain * bw ** order
            zeros = np.zeros(order)
        else:
            gain = gain * float(np.real(1 / np.prod(-poles)))
            half = bw / 2 / poles
            zeros = np.concatenate([1j * w0 * np.ones(order), -1j * w0 * np.ones(order)])
        root = np.sqrt(half.astype(complex) ** 2 - w0 ** 2)
        poles = np.concatenate([half + root, half - root])
    if not analog:
        fs2 = 4.0
        gain = gain * float(np.real(np.prod(fs2 - zeros) / np.prod(fs2 - poles)))
        extra = poles.size - zeros.size
        zeros = np.concatenate([(fs2 + zeros) / (fs2 - zeros), -np.ones(extra)])
        poles = (fs2 + poles) / (fs2 - poles)
    top = gain * np.real(np.atleast_1d(np.poly(zeros)))
    bottom = np.real(np.poly(poles))
    return np.concatenate([np.zeros(bottom.size - top.size), top]), bottom


def filter_args(name, a, n, ripple):
    base = 3 if ripple else 2
    need(name, a, base)
    order, wn = scalar(a[0], "L'ordre"), vec(a[base - 1]).real
    words = [text_of(v).lower() for v in a[base:]]
    analog = "s" in words
    words = [w for w in words if w != "s"]
    kinds = {"low": "low", "high": "high", "bandpass": "bandpass", "stop": "stop", "bandstop": "stop"}
    if words and words[0] not in kinds:
        raise MError(f"{name} : type inconnu (low, high, bandpass ou stop).")
    kind = kinds[words[0]] if words else ("bandpass" if wn.size == 2 else "low")
    rp = scalar(a[1], "L'ondulation") if ripple else None
    b, den = band_design(order, wn, kind, analog, rp)
    return tuple([row(b), row(den)][:max(n, 1)])


@builtin("butter", "[b, a] = butter(n, Wn, type)", "Filtre de Butterworth")
def _butter(it, a, n):
    return filter_args("butter", a, n, False)


@builtin("cheby1", "[b, a] = cheby1(n, Rp, Wn, type)", "Filtre de Tchebychev de type I")
def _cheby1(it, a, n):
    return filter_args("cheby1", a, n, True)


def window(kind, size, periodic=False, beta=0.5):
    size = int(size)
    if size < 0:
        raise MError("La longueur d'une fenêtre doit être positive.")
    limit(size, 1)
    if size <= 1:
        return np.ones(size)
    total = size + 1 if periodic else size
    x = np.arange(total) / (total - 1)
    if kind == "hamming":
        w = 0.54 - 0.46 * np.cos(2 * np.pi * x)
    elif kind == "hann":
        w = 0.5 - 0.5 * np.cos(2 * np.pi * x)
    elif kind == "hanning":                            # sans les deux zéros des bords
        x = np.arange(1, size + 1) / (size + (0 if periodic else 1))
        return 0.5 - 0.5 * np.cos(2 * np.pi * x)
    elif kind == "blackman":
        w = 0.42 - 0.5 * np.cos(2 * np.pi * x) + 0.08 * np.cos(4 * np.pi * x)
    elif kind == "bartlett":
        w = 1 - np.abs(2 * x - 1)
    elif kind == "kaiser":
        w = special.i0(beta * np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, None))) / special.i0(beta)
    else:
        w = np.ones(total)
    return w[:size]


def add_window(name):
    def f(it, a, n):
        need(name, a, 1)
        option = text_of(a[1]).lower() if len(a) > 1 and isinstance(a[1], Char) else ""
        beta = scalar(a[1]) if name == "kaiser" and len(a) > 1 else 0.5
        return col(window(name, scalar(a[0], "La longueur"), option == "periodic", beta))
    builtin(name, f"w = {name}(n)", "Fenêtre pour l'analyse des signaux")(f)


for _name in ("hamming", "hann", "hanning", "blackman", "bartlett", "rectwin", "kaiser"):
    add_window(_name)


@builtin("fir1", "b = fir1(n, Wn, type)", "Filtre à réponse finie (méthode de la fenêtre de Hamming)")
def _fir1(it, a, n):
    need("fir1", a, 2)
    order, wn = scalar(a[0], "L'ordre"), vec(a[1]).real
    if order != int(order) or not 1 <= order <= 5000 or np.any(wn <= 0) or np.any(wn >= 1) or wn.size > 2:
        raise MError("fir1 : ordre entier de 1 à 5000, et une ou deux fréquences entre 0 et 1.")
    order = int(order)
    kind = text_of(a[2]).lower() if len(a) > 2 and isinstance(a[2], Char) else ("bandpass" if wn.size == 2 else "low")
    if kind in ("high", "stop") and order % 2:
        order += 1
    m = np.arange(order + 1) - order / 2
    low = lambda f: f * np.sinc(f * m)
    delta = (m == 0).astype(float)
    if kind == "low":
        h, center = low(wn[0]), 0.0
    elif kind == "high":
        h, center = delta - low(wn[0]), 1.0
    elif kind == "bandpass":
        h, center = low(wn[1]) - low(wn[0]), wn.mean()
    elif kind == "stop":
        h, center = delta - (low(wn[1]) - low(wn[0])), 0.0
    else:
        raise MError("fir1 : type inconnu (low, high, bandpass ou stop).")
    h = h * window("hamming", order + 1)
    return row(h / abs(np.sum(h * np.exp(-1j * np.pi * center * np.arange(order + 1)))))


# ------------------------------------------------------------------ décibels et formes d'onde
def elementwise(name, usage, doc, f):
    def g(it, a, n):
        need(name, a, 1)
        x = np.asarray(numeric(a[0]))
        x = x.astype(complex if np.iscomplexobj(x) else float)
        with np.errstate(all="ignore"):
            return num(np.asarray(f(x)))
    builtin(name, usage, doc)(g)


elementwise("mag2db", "mag2db(x)", "Amplitude vers décibels", lambda x: 20 * np.log10(np.where(x.real < 0, np.nan, x.real)))
elementwise("db2mag", "db2mag(x)", "Décibels vers amplitude", lambda x: 10 ** (x / 20))
elementwise("pow2db", "pow2db(x)", "Puissance vers décibels", lambda x: 10 * np.log10(np.where(x.real < 0, np.nan, x.real)))
elementwise("db2pow", "db2pow(x)", "Décibels vers puissance", lambda x: 10 ** (x / 10))
elementwise("db", "db(x)", "Valeur en décibels (amplitude)", lambda x: 20 * np.log10(np.abs(x)))


def wave(name, usage, doc, f):
    def g(it, a, n):
        need(name, a, 1)
        t = np.asarray(numeric(a[0]), dtype=float)
        return num(f(t, [scalar(v) for v in a[1:]]))
    builtin(name, usage, doc)(g)


wave("square", "square(t, rapport)", "Signal carré de période 2π", lambda t, p: np.where(np.mod(t, 2 * np.pi) < 2 * np.pi * (p[0] if p else 50) / 100, 1.0, -1.0))


def _saw(t, p):
    width = p[0] if p else 1.0
    x = np.mod(t, 2 * np.pi) / (2 * np.pi)
    up = 2 * x / width - 1 if width else 1.0
    down = 1 - 2 * (x - width) / (1 - width) if width < 1 else -1.0
    return np.where(x < width, up, down)


wave("sawtooth", "sawtooth(t, largeur)", "Signal en dents de scie", _saw)
wave("rectpuls", "rectpuls(t, largeur)", "Impulsion rectangulaire", lambda t, p: ((t >= -(p[0] if p else 1) / 2) & (t < (p[0] if p else 1) / 2)).astype(float))
wave("tripuls", "tripuls(t, largeur)", "Impulsion triangulaire", lambda t, p: np.clip(1 - 2 * np.abs(t) / (p[0] if p else 1), 0, None))


@builtin("chirp", "y = chirp(t, f0, t1, f1)", "Sinusoïde dont la fréquence monte")
def _chirp(it, a, n):
    need("chirp", a, 4)
    t = np.asarray(numeric(a[0]), dtype=float)
    f0, t1, f1 = scalar(a[1]), scalar(a[2]), scalar(a[3])
    if t1 == 0:
        raise MError("chirp : t1 ne doit pas être nul.")
    return num(np.cos(2 * np.pi * (f0 * t + (f1 - f0) / t1 * t ** 2 / 2)))


@builtin("downsample", "y = downsample(x, n, decalage)", "Garde une valeur sur n")
def _downsample(it, a, n):
    need("downsample", a, 2)
    k, shift = int(scalar(a[1])), int(scalar(a[2])) if len(a) > 2 else 0
    if k < 1 or not 0 <= shift < k:
        raise MError("downsample : n doit être positif et le décalage entre 0 et n-1.")
    return like(a[0], vec(a[0])[shift::k])


@builtin("upsample", "y = upsample(x, n, decalage)", "Insère n-1 zéros entre les valeurs")
def _upsample(it, a, n):
    need("upsample", a, 2)
    x, k, shift = vec(a[0]), int(scalar(a[1])), int(scalar(a[2])) if len(a) > 2 else 0
    if k < 1 or not 0 <= shift < k:
        raise MError("upsample : n doit être positif et le décalage entre 0 et n-1.")
    limit(x.size, k)
    y = np.zeros(x.size * k, dtype=x.dtype)
    y[shift::k] = x
    return like(a[0], y)


# ------------------------------------------------------------------ spectres et pics
def spectrum(x, w, nfft, fs):
    """Densité spectrale d'un bloc (fenêtre w), d'un côté seulement."""
    y = x * w
    if y.size > nfft:                                   # repli des échantillons en trop, comme Matlab
        y = np.pad(y, (0, -y.size % nfft)).reshape((-1, nfft)).sum(axis=0)
    p = np.abs(np.fft.fft(y, nfft)) ** 2 / (fs * np.sum(w ** 2))
    p = p[:nfft // 2 + 1]
    p[1:(nfft + 1) // 2] *= 2
    return p


def show_spectrum(it, f, p, fs, n):
    if n:
        return tuple([col(p), col(f)][:max(n, 1)])
    with np.errstate(all="ignore"):
        curves(it, f, [10 * np.log10(p)], "Densité spectrale de puissance",
               "Fréquence (Hz)" if fs else "Pulsation (rad/échantillon)", "Puissance (dB)")


@builtin("periodogram", "[p, f] = periodogram(x, fenetre, nfft, fs)", "Spectre de puissance d'un signal")
def _periodogram(it, a, n):
    need("periodogram", a, 1)
    x = vec(a[0]).real
    w = vec(a[1]).real if len(a) > 1 and numeric(a[1]).size else np.ones(x.size)
    if w.size != x.size:
        raise MError("periodogram : la fenêtre doit avoir la longueur du signal.")
    nfft = int(scalar(a[2])) if len(a) > 2 and numeric(a[2]).size else max(256, 2 ** int(np.ceil(np.log2(max(x.size, 1)))))
    fs = scalar(a[3], "fs") if len(a) > 3 else None
    limit(nfft, 1)
    p = spectrum(x, w, nfft, fs or 2 * np.pi)
    return show_spectrum(it, np.arange(p.size) * (fs or 2 * np.pi) / nfft, p, fs, n)


@builtin("pwelch", "[p, f] = pwelch(x, fenetre, recouvrement, nfft, fs)", "Spectre moyenné (méthode de Welch)")
def _pwelch(it, a, n):
    need("pwelch", a, 1)
    x = vec(a[0]).real
    given = lambda k: len(a) > k and numeric(a[k]).size > 0
    if given(1):
        w = vec(a[1]).real
        w = window("hamming", w[0]) if w.size == 1 else w
    else:
        w = window("hamming", max(1, int(x.size / 4.5)))
    size = w.size
    over = int(scalar(a[2])) if given(2) else size // 2
    if size > x.size or size < 1 or not 0 <= over < size:
        raise MError("pwelch : la fenêtre ou le recouvrement ne convient pas à la longueur du signal.")
    nfft = int(scalar(a[3])) if given(3) else max(256, 2 ** int(np.ceil(np.log2(size))))
    fs = scalar(a[4], "fs") if len(a) > 4 else None
    starts = range(0, x.size - size + 1, size - over)
    limit(nfft, len(starts))
    p = sum(spectrum(x[s:s + size], w, nfft, fs or 2 * np.pi) for s in starts) / len(starts)
    return show_spectrum(it, np.arange(p.size) * (fs or 2 * np.pi) / nfft, p, fs, n)


def prominence(y, i):
    low = []
    for side in (y[:i][::-1], y[i + 1:]):
        higher = np.nonzero(side > y[i])[0]
        part = side[:higher[0]] if higher.size else side
        low.append(np.nanmin(part) if part.size else y[i])
    return y[i] - max(low)


@builtin("findpeaks", "[pics, positions] = findpeaks(y, x, ...)", "Trouve les maximums locaux")
def _findpeaks(it, a, n):
    need("findpeaks", a, 1)
    y = vec(a[0]).real
    rest = list(a[1:])
    x = None
    if rest and not isinstance(rest[0], Char):
        x = vec(rest.pop(0)).real
        if x.size == 1 and y.size > 1:
            x = np.arange(y.size) / x[0]
        if x.size != y.size:
            raise MError("findpeaks : x et y doivent avoir la même taille.")
    where = np.arange(1, y.size + 1) if x is None else x
    options = {}
    if len(rest) % 2:
        raise MError("findpeaks : les options vont par paires nom, valeur.")
    for key, value in zip(rest[::2], rest[1::2]):
        options[text_of(key).lower()] = value
    known = {"minpeakheight", "minpeakdistance", "minpeakprominence", "npeaks", "sortstr", "threshold"}
    if set(options) - known:
        raise MError("findpeaks : options possibles : MinPeakHeight, MinPeakDistance, MinPeakProminence, Threshold, NPeaks, SortStr.")
    peaks, i = [], 1
    while i < y.size - 1:
        j = i
        while j < y.size - 1 and y[j + 1] == y[i]:          # sommet plat : le premier point
            j += 1
        if y[i] > y[i - 1] and j < y.size - 1 and y[j + 1] < y[i]:
            peaks.append(i)
        i = j + 1
    limit(len(peaks), 1)
    if "minpeakheight" in options:
        peaks = [k for k in peaks if y[k] >= scalar(options["minpeakheight"])]
    if "threshold" in options:
        t = scalar(options["threshold"])
        peaks = [k for k in peaks if y[k] - max(y[k - 1], y[k + 1]) >= t]
    if "minpeakprominence" in options:
        if len(peaks) * y.size > 50_000_000:
            raise MError("findpeaks : signal trop long pour MinPeakProminence.")
        peaks = [k for k in peaks if prominence(y, k) >= scalar(options["minpeakprominence"])]
    if "minpeakdistance" in options:
        d, kept = scalar(options["minpeakdistance"]), []
        for k in sorted(peaks, key=lambda k: -y[k]):
            if all(abs(where[k] - where[j]) > d for j in kept):
                kept.append(k)
        peaks = sorted(kept)
    if "sortstr" in options:
        order = text_of(options["sortstr"]).lower()
        if order != "none":
            peaks = sorted(peaks, key=lambda k: y[k], reverse=order == "descend")
    if "npeaks" in options:
        peaks = peaks[:int(scalar(options["npeaks"]))]
    idx = np.array(peaks, dtype=int)
    if n == 0:
        curves(it, where, [y], "Pics", "x", "y")
        it.figures.axes().plot(where[idx], y[idx], "v")
        return None
    return tuple([like(a[0], y[idx]), like(a[0], where[idx])][:max(n, 1)])
