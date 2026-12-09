"""Vitesse : garde-fou contre le retour des boucles quadratiques (limites larges, machine lente comprise)."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.interpreteur import Interpreter
CASES = [("matrice remplie 300x300", "A=zeros(300); for i=1:300, for j=1:300, A(i,j)=i+j; end, end", 6),
         ("vecteur qui grandit 20000", "v=[]; for i=1:20000, v(end+1)=i; end", 4),
         ("cellule qui grandit 5000", "c={}; for i=1:5000, c{end+1}=i; end", 3),
         ("boucle for 200000", "s=0; for i=1:200000, s=s+i*2; end", 6),
         ("if et mod 100000", "n=0; for i=1:100000, if mod(i,2)==0, n=n+1; else n=n-1; end, end", 6)]
bad = []
for name, code, limit in CASES:
    it = Interpreter(write=lambda s: None, read=lambda p: "o"); t = time.time(); it.run(code); d = time.time() - t
    print(("OK    " if d < limit else "ECHEC ") + f"{name} : {d:.2f} s (limite {limit} s)")
    if d >= limit: bad.append(name)
print(f"{len(bad)} échec(s)" if bad else "vitesse : tout est bon"); sys.exit(1 if bad else 0)
