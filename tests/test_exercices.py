"""Exercices guidés : chaque exercice a une solution de référence qui doit réussir, et le code de départ doit échouer."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from minilab import exercices as X

SOL = {
 "calcul": "r = 12*7 - 5;", "vecteur": "v = 1:2:9; s = sum(v);", "statistiques": "x=[12 15 9 20 14]; m = mean(x); M = max(x);",
 "matrice": "A=magic(4); t = trace(A); c = A(:,2)';", "boucle": "s=0; for k=1:10, s=s+k^2; end",
 "pairs": "v=1:20; p = v(mod(v,2)==0);", "texte": "s='MiniLab'; n=length(s); u=upper(s);", "tri": "x=[5 2 9 1]; y=sort(x,'descend');",
 "cellules": "c={'a','bb','ccc'}; L=cellfun(@length,c);",
 "signe": "function r=signe(x)\n if x>0, r='positif'; elseif x<0, r='negatif'; else, r='nul'; end\nend",
 "factorielle": "function r=factorielle(n)\n r=1; for k=2:n, r=r*k; end\nend",
 "fibonacci": "function r=fib(n)\n if n<=2, r=1; else, r=fib(n-1)+fib(n-2); end\nend",
 "affichage": "nom='Ana'; fprintf('Bonjour, %s !\\n', nom);"}
assert set(SOL) == set(X.BY_ID), set(X.BY_ID) ^ set(SOL)
for k, code in SOL.items():
    r = X.check(k, code)
    assert r["ok"], (k, r)
    assert not X.check(k, X.BY_ID[k][5])["ok"], ("le départ ne doit pas réussir", k)
r = X.check("boucle", "s = 0;\nwhile true, end")
assert not r["ok"] and "trop longtemps" in r["results"][0]["text"]
assert not X.check("calcul", "r = 1 +")["ok"]
assert not X.check("signe", SOL["signe"].replace("'nul'", "'zero'"))["ok"]
for e in X.EXERCICES: assert len(e[2]) == len(e[3]) == len(e[4]) == 2 and e[1] in (1, 2, 3)
print(len(SOL), "exercices : OK")
