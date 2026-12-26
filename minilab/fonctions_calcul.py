"""Calcul (1.3.4) : creuses, solveurs itératifs, grilles, polynômes, géométrie, bits.
Écrit pour MiniLab avec numpy, scipy.linalg et scipy.special seulement (présents dans les installateurs distribués)."""
import numpy as np
from .paresseux import linalg, special

from .analyse import MError
from .valeurs import Char, Cell, Struct, Integer, num, numeric, scalar, integer, text_of
from .fonctions import BUILTINS, builtin, limit
from .fonctions_plus import bool_, cell_of, evaluator
from .fonctions_compat import need, mat, cval, real, elem, plusc


def alias(name, target):
    builtin(name, name)(BUILTINS[target])


def col(x):
    return mat(np.asarray(x).reshape((-1, 1)))


def row(x):
    return mat(np.asarray(x).reshape((1, -1)))


# ------------------------------------------------------------------ angles et fonctions spéciales
elem("acotd", lambda x: np.degrees(np.arctan(1 / x)))
elem("acscd", lambda x: np.degrees(np.arcsin(1 / x)))
elem("asecd", lambda x: np.degrees(np.arccos(1 / x)))
elem("erfcx", special.erfcx)
elem("erfi", special.erfi)
elem("dawson", special.dawsn)
elem("sinint", lambda x: special.sici(x)[0])
elem("cosint", lambda x: special.sici(x)[1])
elem("betaincinv", lambda y, a, b: special.betaincinv(a, b, y), 3)
elem("gammaincinv", lambda y, a: special.gammaincinv(a, y), 2)


@builtin("airy", "w = airy(x) // airy(k, x)")
def _airy(it, a, n):
    need("airy", a, 1)
    k, x = (integer(a[0]), cval(a[1])) if len(a) > 1 else (0, cval(a[0]))
    if k not in (0, 1, 2, 3):
        raise MError("airy : k vaut 0, 1, 2 ou 3.")
    return mat(special.airy(x)[k])


@builtin("legendre", "P = legendre(n, x)")
def _legendre(it, a, n):
    need("legendre", a, 2)
    degree, x = integer(a[0]), real(a[1]).flatten(order="F")
    if degree < 0:
        raise MError("legendre : le degré doit être positif.")
    limit(degree + 1, x.size)
    return mat(np.array([special.lpmv(m, degree, x) for m in range(degree + 1)]))


# ------------------------------------------------------------------ matrices « creuses » (stockées pleines)
def _triplets(i, j, v, m, nn, who):
    i, j = i.flatten(order="F"), j.flatten(order="F")
    v = v.flatten(order="F")
    size = max(i.size, j.size, v.size)
    try:
        i, j, v = (np.broadcast_to(t, (size,)) for t in (i, j, v))
    except ValueError:
        raise MError(f"{who} : i, j et v doivent avoir la même taille.")
    if size and (np.any(i < 1) or np.any(j < 1) or np.any(i != np.round(i)) or np.any(j != np.round(j))):
        raise MError(f"{who} : les indices sont des entiers à partir de 1.")
    m = m if m is not None else (int(i.max()) if size else 0)
    nn = nn if nn is not None else (int(j.max()) if size else 0)
    if size and (i.max() > m or j.max() > nn):
        raise MError(f"{who} : un indice dépasse la taille demandée.")
    limit(m, nn)
    out = np.zeros((m, nn), dtype=v.dtype if np.iscomplexobj(v) else float)
    np.add.at(out, (i.astype(int) - 1, j.astype(int) - 1), v)
    return out


@builtin("sparse", "S = sparse(i, j, v, m, n) // sparse(A)")
def _sparse(it, a, n):
    need("sparse", a, 1)
    if len(a) == 1:
        return mat(cval(a[0]).copy())
    if len(a) == 2:
        limit(integer(a[0]), integer(a[1]))
        return mat(np.zeros((integer(a[0]), integer(a[1]))))
    m, nn = (integer(a[3]), integer(a[4])) if len(a) > 4 else (None, None)
    return mat(_triplets(real(a[0]), real(a[1]), cval(a[2]), m, nn, "sparse"))


builtin("full", "A = full(S)")(lambda it, a, n: a[0])
builtin("issparse", "issparse(A)  // toujours faux : MiniLab stocke les matrices en entier")(lambda it, a, n: bool_(False))
builtin("spalloc", "S = spalloc(m, n, nz)")(lambda it, a, n: _sparse(it, a[:2], 1))


@builtin("spconvert", "S = spconvert(T)  // T : lignes [i j v]")
def _spconvert(it, a, n):
    t = cval(a[0])
    if t.ndim != 2 or t.shape[1] not in (3, 4):
        raise MError("spconvert : donnez des lignes [i j valeur].")
    v = t[:, 2] + (1j * t[:, 3] if t.shape[1] == 4 else 0)
    return mat(_triplets(t[:, 0].real, t[:, 1].real, v, None, None, "spconvert"))


@builtin("speye", "I = speye(m, n)")
def _speye(it, a, n):
    m = integer(a[0]) if a else 1
    nn = integer(a[1]) if len(a) > 1 else m
    limit(m, nn)
    return mat(np.eye(max(m, 0), max(nn, 0)))


@builtin("spones", "R = spones(S)")
def _spones(it, a, n):
    return mat((cval(a[0]) != 0).astype(float))


@builtin("spdiags", "A = spdiags(B, d, m, n) // [B, d] = spdiags(A)")
def _spdiags(it, a, n):
    need("spdiags", a, 1)
    if len(a) == 1:
        A = cval(a[0])
        m, nn = A.shape
        d = [k for k in range(-m + 1, nn) if np.any(np.diagonal(A, k))]
        L = min(m, nn)
        B = np.zeros((L, len(d)), dtype=A.dtype)
        for c, k in enumerate(d):
            v = np.diagonal(A, k)
            start = (max(k, 0) if m < nn else max(-k, 0) * 0)
            if m >= nn:
                start = max(k, 0)
                B[start:start + v.size, c] = v
            else:
                start = max(-k, 0)
                B[start:start + v.size, c] = v
        return mat(B), col(np.array(d, dtype=float))
    need("spdiags", a, 4)
    B, d = cval(a[0]), real(a[1]).flatten()
    m, nn = integer(a[2]), integer(a[3])
    limit(m, nn)
    if B.shape[1] != d.size:
        raise MError("spdiags : B doit avoir une colonne par diagonale.")
    out = np.zeros((m, nn), dtype=B.dtype if np.iscomplexobj(B) else float)
    for c, k in enumerate(d.astype(int)):
        for r in range(m):
            s = r + k
            if 0 <= s < nn:
                index = s if m >= nn else r
                if index < B.shape[0]:
                    out[r, s] = B[index, c]
    return mat(out)


def _random_sparse(a, draw, who):
    if len(a) == 1:
        A = real(a[0])
        out = np.zeros(A.shape)
        out[A != 0] = draw(int(np.count_nonzero(A)))
        return mat(out)
    need(who, a, 3)
    m, nn, density = integer(a[0]), integer(a[1]), float(scalar(a[2]))
    limit(m, nn)
    out = np.zeros(m * nn)
    k = min(m * nn, int(round(density * m * nn)))
    out[np.random.choice(m * nn, k, replace=False)] = draw(k)
    return mat(out.reshape((m, nn)))


builtin("sprand", "S = sprand(m, n, densite)")(lambda it, a, n: _random_sparse(a, np.random.random, "sprand"))
builtin("sprandn", "S = sprandn(m, n, densite)")(lambda it, a, n: _random_sparse(a, np.random.standard_normal, "sprandn"))


# ------------------------------------------------------------------ solveurs itératifs
def _operator(it, A):
    from .valeurs import Func
    if isinstance(A, Func):
        f = evaluator(it, A)
        return lambda v: np.asarray(f(v.reshape((-1, 1)))).flatten()
    M = cval(A)
    return lambda v: M @ v


def _krylov(who, symmetric):
    def solve(it, a, n):
        need(who, a, 2)
        A, b = _operator(it, a[0]), cval(a[1]).flatten()
        tol = float(scalar(a[2])) if len(a) > 2 and numeric(a[2]).size else 1e-6
        maxit = integer(a[3]) if len(a) > 3 and numeric(a[3]).size else min(max(b.size, 20), 1000)
        x = np.zeros(b.size, dtype=b.dtype)
        r = b - A(x)
        norm_b = np.linalg.norm(b) or 1.0
        iterations, p, z, rho = 0, None, None, None
        if symmetric:                                            # gradient conjugué
            p, rho = r.copy(), np.vdot(r, r)
            while np.linalg.norm(r) > tol * norm_b and iterations < maxit:
                q = A(p)
                alpha = rho / np.vdot(p, q)
                x, r = x + alpha * p, r - alpha * q
                rho, old = np.vdot(r, r), rho
                p = r + (rho / old) * p
                iterations += 1
        else:                                                    # GMRES sans redémarrage
            beta = np.linalg.norm(r)
            Q = [r / beta] if beta else []
            H = np.zeros((maxit + 1, maxit), dtype=complex if np.iscomplexobj(b) else float)
            while beta > tol * norm_b and iterations < min(maxit, b.size):
                k = iterations
                w = A(Q[k])
                for j in range(k + 1):
                    H[j, k] = np.vdot(Q[j], w)
                    w = w - H[j, k] * Q[j]
                H[k + 1, k] = np.linalg.norm(w)
                iterations += 1
                e1 = np.zeros(k + 2)
                e1[0] = beta
                y = np.linalg.lstsq(H[:k + 2, :k + 1], e1, rcond=None)[0]
                x = sum(y[j] * Q[j] for j in range(k + 1))
                if np.linalg.norm(b - A(x)) <= tol * norm_b or abs(H[k + 1, k]) < 1e-14:
                    break
                Q.append(w / H[k + 1, k])
        residual = float(np.linalg.norm(b - A(x)) / norm_b)
        flag = 0 if residual <= tol * 1.01 else 1
        if n < 2 and flag:
            it.write(f"Attention : {who} n'a pas convergé (résidu relatif {residual:.2g}).\n")
        return (col(x), num(float(flag)), num(residual), num(float(iterations)))[:max(n, 1)] if n > 1 else col(x)
    return solve


builtin("pcg", "x = pcg(A, b, tol, maxit)")(_krylov("pcg", True))
for _name in ("gmres", "bicg", "bicgstab", "cgs", "qmr"):
    _extra = 2 if _name == "gmres" else None
    if _name == "gmres":
        _solve = _krylov("gmres", False)
        builtin("gmres", "x = gmres(A, b, restart, tol, maxit)")(
            lambda it, a, n, _s=_solve: _s(it, a[:2] + a[3:5], n))
    else:
        builtin(_name, f"x = {_name}(A, b, tol, maxit)")(_krylov(_name, False))


def _largest(values, k):
    return values[np.argsort(-np.abs(values), kind="stable")][:k]


@builtin("eigs", "d = eigs(A, k) // [V, D] = eigs(A, k)")
def _eigs(it, a, n):
    need("eigs", a, 1)
    A = cval(a[0])
    k = min(integer(a[1]) if len(a) > 1 else 6, A.shape[0])
    w, V = np.linalg.eigh(A) if np.allclose(A, A.conj().T) else np.linalg.eig(A)
    order = np.argsort(-np.abs(w), kind="stable")[:k]
    if not np.iscomplexobj(A) and np.iscomplexobj(w) and np.allclose(w.imag, 0):
        w, V = w.real, V.real
    return col(w[order]) if n < 2 else (mat(V[:, order]), mat(np.diag(w[order])))


@builtin("svds", "s = svds(A, k)")
def _svds(it, a, n):
    A = cval(a[0])
    k = integer(a[1]) if len(a) > 1 else 6
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    k = min(k, s.size)
    return col(s[:k]) if n < 2 else (mat(U[:, :k]), mat(np.diag(s[:k])), mat(Vt[:k].conj().T))


@builtin("sylvester", "X = sylvester(A, B, C)  // résout A*X + X*B = C")
def _sylvester(it, a, n):
    need("sylvester", a, 3)
    return mat(linalg.solve_sylvester(cval(a[0]), cval(a[1]), cval(a[2])))


@builtin("lscov", "x = lscov(A, b, poids)")
def _lscov(it, a, n):
    need("lscov", a, 2)
    A, b = cval(a[0]), cval(a[1])
    if len(a) > 2:
        V = cval(a[2])
        if min(V.shape) == 1:
            w = np.sqrt(V.flatten().real)[:, None]
            A, b = A * w, b * w
        else:
            L = np.linalg.cholesky(V)
            A, b = np.linalg.solve(L, A), np.linalg.solve(L, b)
    return mat(np.linalg.lstsq(A, b, rcond=None)[0])


@builtin("subspace", "angle = subspace(A, B)")
def _subspace(it, a, n):
    return num(float(np.max(linalg.subspace_angles(cval(a[0]), cval(a[1])))))


@builtin("isdefinite", "isdefinite(A)")
def _isdefinite(it, a, n):
    A = cval(a[0])
    return bool_(np.allclose(A, A.conj().T) and bool(np.all(np.linalg.eigvalsh(A) > 0)))


# ------------------------------------------------------------------ tableaux
@builtin("complex", "z = complex(a, b)")
def _complex(it, a, n):
    need("complex", a, 1)
    re_, im = real(a[0]), real(a[1]) if len(a) > 1 else np.zeros((1, 1))
    try:
        re_, im = np.broadcast_arrays(re_, im)
    except ValueError:
        raise MError("complex : les deux arguments doivent avoir la même taille.")
    z = np.empty(re_.shape, dtype=complex)
    z.real, z.imag = re_, im
    return z


@builtin("transpose", "B = transpose(A)  // comme A.'")
def _transpose(it, a, n):
    v = a[0]
    return Cell(v.a.T.copy()) if type(v) is Cell else mat(numeric(v).T.copy())


@builtin("ctranspose", "B = ctranspose(A)  // comme A'")
def _ctranspose(it, a, n):
    return mat(np.conj(numeric(a[0])).T.copy())


@builtin("uplus", "uplus(a)  // comme +a")
def _uplus(it, a, n):
    return a[0]




@builtin("cplxpair", "y = cplxpair(x)")
def _cplxpair(it, a, n):
    x = cval(a[0]).flatten().astype(complex)
    tol = 100 * np.finfo(float).eps
    reals = sorted((z.real for z in x if abs(z.imag) <= tol * max(abs(z), 1)))
    negative = sorted((z for z in x if z.imag < -tol * max(abs(z), 1)), key=lambda z: (z.real, -z.imag))
    positive = [z for z in x if z.imag > tol * max(abs(z), 1)]
    out = []
    for z in negative:
        k = next((i for i, p in enumerate(positive) if abs(p - np.conj(z)) <= 1e3 * tol * max(abs(z), 1)), None)
        if k is None:
            raise MError("cplxpair : les nombres complexes doivent aller par paires conjuguées.")
        positive.pop(k)
        out += [z, np.conj(z)]
    if positive:
        raise MError("cplxpair : les nombres complexes doivent aller par paires conjuguées.")
    y = np.array(out + reals)
    shape = numeric(a[0]).shape
    return col(y) if len(shape) == 2 and shape[1] == 1 else row(y)


@builtin("convn", "C = convn(A, B, forme)")
def _convn(it, a, n):
    A, B = cval(a[0]), cval(a[1])
    nd = max(A.ndim, B.ndim)
    A, B = (M.reshape(M.shape + (1,) * (nd - M.ndim)) for M in (A, B))
    shape = [p + q - 1 for p, q in zip(A.shape, B.shape)]
    limit(*shape)
    out = np.zeros(shape, dtype=np.result_type(A, B))
    for index in np.ndindex(B.shape):
        out[tuple(slice(i, i + s) for i, s in zip(index, A.shape))] += B[index] * A
    form = text_of(a[2]).lower() if len(a) > 2 else "full"
    if form == "same":
        out = out[tuple(slice((q - 1 + 1) // 2, (q - 1 + 1) // 2 + p) for p, q in zip(A.shape, B.shape))]
    elif form == "valid":
        out = out[tuple(slice(q - 1, p) for p, q in zip(A.shape, B.shape))]
    return mat(out)


def _fft_nd(name, f):
    @builtin(name, f"Y = {name}(X)")
    def g(it, a, n):
        out = f(cval(a[0]))
        if name == "ifftn" and np.max(np.abs(out.imag), initial=0) <= 1e-10 * max(np.max(np.abs(out.real), initial=0), 1):
            out = out.real
        return mat(out)


_fft_nd("fftn", np.fft.fftn)
_fft_nd("ifftn", np.fft.ifftn)


def _bits(who, a, k):
    need(who, a, k)
    x = real(a[0])
    if np.any(x < 0) or np.any(x != np.round(x)):
        raise MError(f"{who} : donnez des entiers positifs.")
    bit = real(a[1]).astype(np.int64)
    if np.any(bit < 1) or np.any(bit > 53):
        raise MError(f"{who} : le numéro de bit va de 1 à 53.")
    return x.astype(np.int64), np.left_shift(np.int64(1), bit - 1), a[0]


def _same_type(model, x):
    if isinstance(model, Integer):
        return np.asarray(x).astype(model.dtype).view(Integer)
    return mat(np.asarray(x, dtype=float))


@builtin("bitget", "b = bitget(a, bit)")
def _bitget(it, a, n):
    x, mask, model = _bits("bitget", a, 2)
    return _same_type(model, (x & mask) != 0)


@builtin("bitset", "c = bitset(a, bit, v)")
def _bitset(it, a, n):
    x, mask, model = _bits("bitset", a, 2)
    on = real(a[2]) != 0 if len(a) > 2 else np.array(True)
    return _same_type(model, np.where(on, x | mask, x & ~mask))


@builtin("bitcmp", "c = bitcmp(a, type)")
def _bitcmp(it, a, n):
    v = a[0]
    if isinstance(v, Integer):
        return np.invert(v.view(np.ndarray)).view(Integer)
    kind = text_of(a[1]) if len(a) > 1 else "double"
    top = {"uint8": 8, "uint16": 16, "uint32": 32}.get(kind, 53)
    return mat((((1 << top) - 1) - real(v).astype(np.int64)).astype(float))


# ------------------------------------------------------------------ grilles et dérivées
def _spacing(a, k, ndim):
    steps = [1.0] * ndim
    values = [float(scalar(v)) for v in a[k:]]
    if len(values) == 1:
        steps = values * ndim
    elif len(values) == ndim:
        steps = [values[1], values[0]] + values[2:]              # ordre Matlab : hx (colonnes) puis hy
    elif values:
        raise MError("Donnez un pas, ou un pas par dimension.")
    return steps


@builtin("del2", "L = del2(U, h)  // laplacien discret divisé par 4")
def _del2(it, a, n):
    U = cval(a[0])
    axes_ = [k for k, s in enumerate(U.shape) if s > 1] or [0]
    steps = _spacing(a, 1, U.ndim)
    total = np.zeros(U.shape, dtype=U.dtype if np.iscomplexobj(U) else float)
    for axis in axes_:
        v = np.moveaxis(U, axis, 0)
        if v.shape[0] < 3:
            continue
        d = np.empty(v.shape, dtype=total.dtype)
        d[1:-1] = v[2:] - 2 * v[1:-1] + v[:-2]
        d[0] = 2 * d[1] - d[2] if v.shape[0] > 3 else d[1]
        d[-1] = 2 * d[-2] - d[-3] if v.shape[0] > 3 else d[-2]
        total += np.moveaxis(d, 0, axis) / steps[axis] ** 2
    return mat(total / (2 * max(len(axes_), 2)))


def _field(a, who):
    need(who, a, 2)
    if len(a) >= 4:
        x, y, u, v = (real(t) for t in a[:4])
        return x[0, :], y[:, 0], u, v
    u, v = real(a[0]), real(a[1])
    return np.arange(1.0, u.shape[1] + 1), np.arange(1.0, u.shape[0] + 1), u, v


@builtin("divergence", "d = divergence(X, Y, U, V)")
def _divergence(it, a, n):
    x, y, u, v = _field(a, "divergence")
    return mat(np.gradient(u, x, axis=1) + np.gradient(v, y, axis=0))


@builtin("curl", "[curlz, cav] = curl(X, Y, U, V)  // une seule sortie : vitesse angulaire")
def _curl(it, a, n):
    x, y, u, v = _field(a, "curl")
    z = np.gradient(v, x, axis=1) - np.gradient(u, y, axis=0)
    return (mat(z), mat(z / 2)) if n > 1 else mat(z / 2)


@builtin("interpft", "y = interpft(x, n)")
def _interpft(it, a, n):
    need("interpft", a, 2)
    x = cval(a[0])
    size = integer(a[1])
    flat = x.flatten()
    limit(size)
    f = np.fft.fft(flat)
    m = flat.size
    if size < m:
        raise MError("interpft : n doit être au moins la longueur de x.")
    padded = np.zeros(size, dtype=complex)
    half = (m + 1) // 2
    padded[:half] = f[:half]
    padded[size - (m - half):] = f[half:]
    if m % 2 == 0:
        padded[m // 2] = padded[size - m // 2] = f[m // 2] / (2 if size > m else 1)
    y = np.fft.ifft(padded) * (size / m)
    if not np.iscomplexobj(x):
        y = y.real
    return col(y) if x.ndim == 2 and x.shape[1] == 1 else row(y)




# ------------------------------------------------------------------ intégrales
def _nodes(lo, hi, panels=24, order=16):
    t, w = np.polynomial.legendre.leggauss(order)
    edges = np.linspace(lo, hi, panels + 1)
    half = np.diff(edges) / 2
    mid = edges[:-1] + half
    return (mid[:, None] + half[:, None] * t).ravel(), (half[:, None] * w).ravel()


@builtin("integral3", "q = integral3(f, xmin, xmax, ymin, ymax, zmin, zmax)")
def _integral3(it, a, n):
    need("integral3", a, 7)
    f = evaluator(it, a[0])
    xs, wx = _nodes(float(scalar(a[1])), float(scalar(a[2])), 4, 12)
    total = 0.0
    for x, w in zip(xs, wx):
        def bound(v, *args):
            from .valeurs import Func
            return float(scalar(numeric(evaluator(it, v)(*args)))) if isinstance(v, Func) else float(scalar(v))
        ys, wy = _nodes(bound(a[3], x), bound(a[4], x), 4, 12)
        for y, v in zip(ys, wy):
            zs, wz = _nodes(bound(a[5], x, y), bound(a[6], x, y), 4, 12)
            values = f(np.full((1, zs.size), x), np.full((1, zs.size), y), zs.reshape((1, -1)))
            total += w * v * float(np.sum(wz * np.broadcast_to(np.asarray(values).ravel(), zs.shape)))
    return num(total)


alias("triplequad", "integral3")
alias("quadv", "integral")
alias("quad2d", "integral2")


# ------------------------------------------------------------------ polynômes par morceaux
@builtin("mkpp", "pp = mkpp(ruptures, coefficients)")
def _mkpp(it, a, n):
    need("mkpp", a, 2)
    breaks = real(a[0]).flatten()
    coefs = real(a[1])
    pieces = breaks.size - 1
    if pieces < 1 or coefs.size % pieces:
        raise MError("mkpp : le nombre de coefficients ne correspond pas aux ruptures.")
    coefs = coefs.reshape((pieces, -1))
    return Struct({"form": Char.of("pp"), "breaks": row(breaks), "coefs": mat(coefs), "pieces": num(float(pieces)),
                   "order": num(float(coefs.shape[1])), "dim": num(1.0)})


@builtin("unmkpp", "[ruptures, coefs, morceaux, ordre, dim] = unmkpp(pp)")
def _unmkpp(it, a, n):
    pp = a[0]
    if not isinstance(pp, Struct) or "breaks" not in pp.f:
        raise MError("unmkpp : donnez une structure créée par mkpp, spline ou pchip.")
    return tuple(pp.f[k] for k in ("breaks", "coefs", "pieces", "order", "dim"))[:max(n, 1)]


if "ppval" not in BUILTINS:
    @builtin("ppval", "v = ppval(pp, x)")
    def _ppval(it, a, n):
        breaks, coefs = real(a[0].f["breaks"]).flatten(), real(a[0].f["coefs"])
        x = real(a[1])
        i = np.clip(np.searchsorted(breaks, x, side="right") - 1, 0, breaks.size - 2)
        dx = x - breaks[i]
        out = np.zeros(x.shape)
        for c in range(coefs.shape[1]):
            out = out * dx + coefs[i, c]
        return mat(out)


@builtin("residue", "[r, p, k] = residue(b, a)")
def _residue(it, a, n):
    need("residue", a, 2)
    if len(a) == 3:                                              # recomposition : [b, a] = residue(r, p, k)
        r, p, k = cval(a[0]).flatten(), cval(a[1]).flatten(), cval(a[2]).flatten()
        den = np.poly(p)
        numerator = np.polymul(k, den) if k.size else np.zeros(1)
        seen = {}
        for ri, pi in zip(r, p):
            key = next((q for q in seen if abs(q - pi) < 1e-7), pi)
            seen[key] = seen.get(key, 0) + 1
            others = list(p)
            for _ in range(seen[key]):
                others.pop(int(np.argmin(np.abs(np.array(others) - pi))))
            numerator = np.polyadd(numerator, ri * np.poly(others))
        return row(np.real_if_close(numerator, tol=1000)), row(np.real_if_close(den, tol=1000))
    b, den = cval(a[0]).flatten(), cval(a[1]).flatten()
    if not den.size or den[0] == 0:
        raise MError("residue : le premier coefficient du dénominateur ne doit pas être nul.")
    b, den = b / den[0], den / den[0]
    k, rest = (np.polydiv(b, den) if b.size >= den.size else (np.zeros(0), b))
    poles = np.roots(den)
    poles = poles[np.lexsort((-poles.imag, -np.abs(poles)))]
    groups = []
    for z in poles:
        for g in groups:
            if abs(z - g[0]) < 1e-5 * max(1, abs(z)):
                g.append(z)
                break
        else:
            groups.append([z])
    r, p = [], []
    for g in groups:
        pole, mult = np.mean(g), len(g)
        others = np.poly([z for h in groups if h is not g for z in h]) if len(groups) > 1 else np.ones(1)
        top, bottom = rest.astype(complex), others.astype(complex)
        terms = []
        for order in range(mult):                                # dérivées successives de top/bottom au pôle
            terms.append(np.polyval(top, pole) / np.polyval(bottom, pole) / special.factorial(order))
            top = np.polysub(np.polymul(np.polyder(top), bottom), np.polymul(top, np.polyder(bottom)))
            bottom = np.polymul(bottom, bottom)
        r += terms[::-1]
        p += [pole] * mult
    r, p = np.real_if_close(np.array(r), tol=1e6), np.real_if_close(np.array(p), tol=1e6)
    return col(r), col(p), row(k) if k.size else mat(np.zeros((0, 0)))


@builtin("polyeig", "lambda = polyeig(A0, A1, ...)")
def _polyeig(it, a, n):
    mats = [cval(v) for v in a]
    if len(mats) < 2:
        raise MError("polyeig : donnez au moins deux matrices.")
    size, degree = mats[0].shape[0], len(mats) - 1
    A = np.zeros((size * degree, size * degree), dtype=complex)
    B = np.eye(size * degree, dtype=complex)
    A[:-size or None, size:] = np.eye(size * (degree - 1))
    for k in range(degree):
        A[-size:, k * size:(k + 1) * size] = -mats[k]
    B[-size:, -size:] = mats[-1]
    w = linalg.eigvals(A, B)
    w = w[np.argsort(np.abs(w), kind="stable")]
    return col(np.real_if_close(w, tol=1e6))


# ------------------------------------------------------------------ géométrie
@builtin("inpolygon", "[dedans, bord] = inpolygon(xq, yq, xv, yv)")
def _inpolygon(it, a, n):
    need("inpolygon", a, 4)
    x, y, xv, yv = real(a[0]), real(a[1]), real(a[2]).flatten(), real(a[3]).flatten()
    inside, edge = np.zeros(x.shape, dtype=bool), np.zeros(x.shape, dtype=bool)
    for k in range(xv.size):
        x1, y1, x2, y2 = xv[k - 1], yv[k - 1], xv[k], yv[k]
        cross = (y1 > y) != (y2 > y)
        with np.errstate(all="ignore"):
            inside ^= cross & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
        d = (x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)
        edge |= (np.abs(d) <= 1e-12) & (x >= min(x1, x2)) & (x <= max(x1, x2)) & (y >= min(y1, y2)) & (y <= max(y1, y2))
    inside |= edge
    return inside if n < 2 else (inside, edge)


@builtin("convhull", "[k, aire] = convhull(x, y)")
def _convhull(it, a, n):
    need("convhull", a, 1)
    if len(a) == 1:
        P = real(a[0])
        x, y = P[:, 0], P[:, 1]
    else:
        x, y = real(a[0]).flatten(), real(a[1]).flatten()
    order = np.lexsort((y, x))

    def half(indices):
        out = []
        for i in indices:
            while len(out) > 1 and (x[out[-1]] - x[out[-2]]) * (y[i] - y[out[-2]]) - (y[out[-1]] - y[out[-2]]) * (x[i] - x[out[-2]]) <= 0:
                out.pop()
            out.append(i)
        return out[:-1]
    hull = half(order) + half(order[::-1])
    if len(hull) < 3:
        raise MError("convhull : il faut au moins trois points non alignés.")
    hull.append(hull[0])
    k = col(np.array(hull, dtype=float) + 1)
    if n < 2:
        return k
    px, py = x[hull], y[hull]
    return k, num(float(abs(np.sum(px[:-1] * py[1:] - px[1:] * py[:-1])) / 2))


@builtin("rectint", "aire = rectint(A, B)  // rectangles [x y largeur hauteur]")
def _rectint(it, a, n):
    A, B = np.atleast_2d(real(a[0])), np.atleast_2d(real(a[1]))
    w = np.minimum(A[:, None, 0] + A[:, None, 2], B[None, :, 0] + B[None, :, 2]) - np.maximum(A[:, None, 0], B[None, :, 0])
    h = np.minimum(A[:, None, 1] + A[:, None, 3], B[None, :, 1] + B[None, :, 3]) - np.maximum(A[:, None, 1], B[None, :, 1])
    return mat(np.clip(w, 0, None) * np.clip(h, 0, None))


def _rotation(name, i, j):
    @builtin(name, f"R = {name}(angle en degrés)")
    def f(it, a, n):
        t = np.radians(float(scalar(a[0])))
        R = np.eye(3)
        c, s = float(special.cosdg(float(scalar(a[0])))), float(special.sindg(float(scalar(a[0]))))
        R[i, i] = R[j, j] = c
        R[i, j], R[j, i] = -s, s
        return mat(R)


_rotation("rotx", 1, 2)
_rotation("roty", 2, 0)
_rotation("rotz", 0, 1)


# ------------------------------------------------------------------ statistiques et divers
@builtin("center", "y = center(x)  // retire la moyenne")
def _center(it, a, n):
    x = real(a[0])
    axis = next((k for k, s in enumerate(x.shape) if s != 1), 0)
    return mat(x - x.mean(axis=axis, keepdims=True))


def _ranks(x):
    order = np.argsort(x, kind="stable")
    r = np.empty(x.size)
    r[order] = np.arange(1, x.size + 1)
    for v in np.unique(x):
        same = x == v
        r[same] = r[same].mean()
    return r


@builtin("spearman", "rho = spearman(x, y)  // corrélation des rangs")
def _spearman(it, a, n):
    x, y = real(a[0]).flatten(), real(a[1]).flatten()
    return num(float(np.corrcoef(_ranks(x), _ranks(y))[0, 1]))


@builtin("kendall", "tau = kendall(x, y)")
def _kendall(it, a, n):
    x, y = real(a[0]).flatten(), real(a[1]).flatten()
    limit(x.size, x.size)
    sx, sy = np.sign(x[:, None] - x[None, :]), np.sign(y[:, None] - y[None, :])
    den = np.sqrt(np.sum(sx != 0) * np.sum(sy != 0))
    return num(float(np.sum(sx * sy) / den))


@builtin("is_function_handle", "is_function_handle(f)")
def _is_handle(it, a, n):
    from .valeurs import Func
    return bool_(isinstance(a[0], Func))


@builtin("rats", "s = rats(x)  // fraction approchée, en texte")
def _rats(it, a, n):
    from fractions import Fraction

    def one(v):
        if not np.isfinite(v):
            return str(v)
        f = Fraction(float(v)).limit_denominator(10000)
        return f"{f.numerator}/{f.denominator}" if f.denominator != 1 else str(f.numerator)
    return Char.of("  ".join(one(v) for v in real(a[0]).flatten()))
