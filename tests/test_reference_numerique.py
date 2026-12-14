"""Justesse numérique : les résultats de MiniLab sont comparés à numpy/scipy (calculs indépendants de notre interpréteur).
Les entrées sont tirées au hasard avec une graine fixe et recopiées dans le code .m ; seule la différence relative compte."""
import os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter
rng = np.random.default_rng(2026)
def lit(a):
    a = np.atleast_2d(a)
    return "[" + "; ".join(" ".join(repr(float(x)) for x in row) for row in a) + "]"
def vecteur(n): return np.round(rng.normal(size=n) * 5, 3)
def matrice(n, m=None): return np.round(rng.normal(size=(n, m or n)) * 3, 3)
CAS = []   # (nom, code .m qui range le résultat dans r, attendu)
for k in range(8):
    n = 2 + k % 4; A = matrice(n); B = matrice(n); b = vecteur(n); v = vecteur(6 + k); w = vecteur(6 + k)
    a, bb = lit(A), lit(B)
    CAS += [(f"A*B {n}", f"r=A*B;", A @ B, {"A": A, "B": B}), (f"A.*B {n}", "r=A.*B;", A * B, {"A": A, "B": B}),
            (f"A' {n}", "r=A';", A.T, {"A": A}), (f"det {n}", "r=det(A);", np.linalg.det(A), {"A": A}),
            (f"inv {n}", "r=inv(A);", np.linalg.inv(A), {"A": A}), (f"A\\b {n}", "r=A\\b;", np.linalg.solve(A, b.reshape(-1, 1)), {"A": A, "b": b.reshape(-1, 1)}),
            (f"trace {n}", "r=trace(A);", np.trace(A), {"A": A}), (f"rank {n}", "r=rank(A);", np.linalg.matrix_rank(A), {"A": A}),
            (f"norm2 {n}", "r=norm(A);", np.linalg.norm(A, 2), {"A": A}), (f"normfro {n}", "r=norm(A,'fro');", np.linalg.norm(A, 'fro'), {"A": A}),
            (f"svd {n}", "r=svd(A);", np.linalg.svd(A, compute_uv=False).reshape(-1, 1), {"A": A}),
            (f"eig sym {n}", "r=sort(eig(A+A'));", np.sort(np.linalg.eigvalsh(A + A.T)).reshape(-1, 1), {"A": A}),
            (f"kron {n}", "r=kron(A,B);", np.kron(A, B), {"A": A, "B": B}), (f"A^2 {n}", "r=A^2;", A @ A, {"A": A}),
            (f"sum {k}", "r=sum(v);", v.sum(), {"v": v}), (f"mean {k}", "r=mean(v);", v.mean(), {"v": v}),
            (f"median {k}", "r=median(v);", np.median(v), {"v": v}), (f"std {k}", "r=std(v);", v.std(ddof=1), {"v": v}),
            (f"var {k}", "r=var(v);", v.var(ddof=1), {"v": v}), (f"prod {k}", "r=prod(v(1:5));", np.prod(v[:5]), {"v": v}),
            (f"cumsum {k}", "r=cumsum(v);", np.cumsum(v), {"v": v}), (f"cumprod {k}", "r=cumprod(v(1:5));", np.cumprod(v[:5]), {"v": v}),
            (f"diff {k}", "r=diff(v);", np.diff(v), {"v": v}), (f"sort {k}", "r=sort(v);", np.sort(v), {"v": v}),
            (f"max/min {k}", "r=[max(v) min(v)];", [v.max(), v.min()], {"v": v}), (f"dot {k}", "r=dot(v,w);", v @ w, {"v": v, "w": w}),
            (f"corrcoef {k}", "c=corrcoef(v,w); r=c(1,2);", np.corrcoef(v, w)[0, 1], {"v": v, "w": w}),
            (f"trapz {k}", "r=trapz(v,w);", (np.trapezoid if hasattr(np, "trapezoid") else np.trapz)(w, np.sort(v)), {"v": np.sort(v), "w": w}),
            (f"norm1 {k}", "r=norm(v,1);", np.abs(v).sum(), {"v": v}), (f"normInf {k}", "r=norm(v,Inf);", np.abs(v).max(), {"v": v}),
            (f"fft {k}", "r=abs(fft(v));", np.abs(np.fft.fft(v)), {"v": v}), (f"cross {k}", "r=cross(v(1:3),w(1:3));", np.cross(v[:3], w[:3]), {"v": v, "w": w}),
            (f"polyfit2 {k}", "r=polyfit(x,y,2);", np.polyfit(np.arange(1, 8), (w[:7] if len(w) >= 7 else np.pad(w, (0, 7 - len(w)))), 2), {"x": np.arange(1, 8.0), "y": (w[:7] if len(w) >= 7 else np.pad(w, (0, 7 - len(w))))}),
            (f"polyval {k}", "r=polyval([1 -2 3],v);", np.polyval([1, -2, 3], v), {"v": v}),
            (f"roots {k}", "r=sort(real(roots([1 -6 11 -6])));", [1, 2, 3], {}),
            (f"interp1 {k}", "r=interp1(x,y,2.5);", np.interp(2.5, np.arange(1, 8), w[:7] if len(w) >= 7 else np.pad(w, (0, 7 - len(w)))), {"x": np.arange(1, 8.0), "y": (w[:7] if len(w) >= 7 else np.pad(w, (0, 7 - len(w))))}),
            (f"mod {k}", "r=mod(v,3);", np.mod(v, 3), {"v": v}), (f"rem {k}", "r=rem(v,3);", np.fmod(v, 3), {"v": v}),
            (f"round/floor/ceil {k}", "r=[round(v(1)) floor(v(2)) ceil(v(3)) fix(v(4))];", [np.floor(v[0] + .5) if v[0] >= 0 else -np.floor(-v[0] + .5), np.floor(v[1]), np.ceil(v[2]), np.trunc(v[3])], {"v": v}),
            (f"exp/log {k}", "r=[exp(v(1)/5) log(abs(v(2))) sqrt(abs(v(3))) sin(v(4)) cos(v(5)) atan2(v(1),v(2))];", [np.exp(v[0] / 5), np.log(abs(v[1])), np.sqrt(abs(v[2])), np.sin(v[3]), np.cos(v[4]), np.arctan2(v[0], v[1])], {"v": v}),
            (f"linspace {k}", f"r=linspace(0,{k+1},7);", np.linspace(0, k + 1, 7), {}), (f"cumsum matrix {n}", "r=cumsum(A,2);", np.cumsum(A, 1), {"A": A}),
            (f"mean matrix {n}", "r=mean(A);", A.mean(0), {"A": A}), (f"std matrix {n}", "r=std(A,0,2);", A.std(1, ddof=1).reshape(-1, 1), {"A": A}),
            (f"reshape {n}", "r=reshape(A,1,[]);", A.reshape(1, -1, order="F"), {"A": A}), (f"triu {n}", "r=triu(A)+tril(B,-1);", np.triu(A) + np.tril(B, -1), {"A": A, "B": B})]
bad = 0; n_ok = 0
for nom, code, want, ins in CAS:
    pre = "".join(f"{k}={lit(v)};\n" for k, v in ins.items())
    pre = pre.replace("[" + "; ".join([""]) , "[")
    out = []; it = Interpreter(write=out.append, read=lambda p: "o"); it.cwd = tempfile.mkdtemp(); it.on_clc = lambda: None
    try:
        it.run(pre + code + "\nfprintf('%.15g ', r);")
        got = np.array([float(x) for x in "".join(out).split()])
        exp = np.asarray(want, dtype=float)
        exp = exp.reshape(-1, order="F") if exp.ndim == 2 else exp.reshape(-1)     # ordre colonne comme Matlab
        ok = got.shape == exp.shape and np.allclose(got, exp, rtol=1e-8, atol=1e-8)
    except Exception as e:
        ok = False; got = repr(getattr(e, "message", e))
    if ok: n_ok += 1
    else: bad += 1; print("✗", nom, "\n   obtenu", got, "\n   attendu", want)
print(f"référence numpy : {n_ok}/{len(CAS)} cas identiques")
sys.exit(1 if bad else 0)
