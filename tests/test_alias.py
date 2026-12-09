"""Écriture sur place A(i)=x : aucune autre variable ne doit voir le changement."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.interpreteur import Interpreter
bad = []
def run(code):
    out = []; it = Interpreter(write=out.append, read=lambda p: "o")
    try: it.run(code)
    except Exception as e: return "ERR " + str(getattr(e, "message", e))
    return " ".join("".join(out).split())
CASES = [
 ("copie B=A", "A=zeros(1,3); B=A; A(2)=5; disp(B); disp(A)", "0 0 0 0 5 0"),
 ("copie B=A (2 indices)", "A=zeros(2); B=A; A(1,2)=7; disp(B(1,2)); disp(A(1,2))", "0 7"),
 ("dans une cellule", "A=zeros(1,2); c={A}; A(1)=9; disp(c{1}); disp(A)", "0 0 9 0"),
 ("dans une structure", "A=zeros(1,2); s.v=A; A(1)=9; disp(s.v); disp(A)", "0 0 9 0"),
 ("argument de fonction", "function r=g(x)\n x(1)=100; r=x;\nend\nA=[1 2 3]; B=g(A); disp(A); disp(B)", "1 2 3 100 2 3"),
 ("fonction anonyme capturée", "A=[1 2 3]; f=@() A; A(1)=50; disp(f()); disp(A)", "1 2 3 50 2 3"),
 ("vue (tranche)", "A=1:5; B=A(2:4); A(3)=0; disp(B); disp(A)", "2 3 4 1 2 0 4 5"),
 ("transposée", "A=[1 2 3]; B=A'; A(1)=9; disp(B'); disp(A)", "1 2 3 9 2 3"),
 ("boucle for sur A", "A=[1 2 3]; s=0; for x=A, A(3)=0; s=s+x; end; disp(s)", "6"),
 ("variable globale", "global G; G=[1 2 3]; H=G; G(1)=7; disp(H); disp(G)", "1 2 3 7 2 3"),
 ("deux affectations de suite", "A=zeros(1,3); A(1)=1; B=A; A(2)=2; B(3)=3; disp(A); disp(B)", "1 2 0 1 0 3"),
 ("croissance", "v=[]; for i=1:5, v(end+1)=i; end; disp(v)", "1 2 3 4 5"),
 ("cellule : ajout, copie intacte", "c={}; for i=1:3, c{end+1}=i*2; end; d=c; c{end+1}='x'; disp(size(c)); disp(size(d))", "1 4 1 3"),
 ("cellule : contenu imbriqué", "c={}; c{end+1}={1,2}; c{end+1}=[3 4]; disp(class(c{1})); disp(c{2})", "cell 3 4"),
 ("cellule : saut d'indice", "e={}; e{3}=4; disp(size(e))", "1 3"),
 ("cellule colonne", "c=cell(2,1); c{end+1}=1; disp(size(c))", "3 1"),
 ("mod et rem scalaires", "disp([mod(7,3) mod(-7,3) mod(7,-3) mod(5,0) rem(-7,3) rem(7,-3) mod(5.5,2)])", "1.0000 2.0000 -2.0000 5.0000 -1.0000 1.0000 1.5000"),
 ("mod avec Inf et NaN", "disp(mod(5,Inf)); disp(mod(NaN,2))", "5 NaN"),
 ("hors limites : erreur propre", "A=zeros(2); A(0)=1", "ERR"),
 ("indice non entier : erreur propre", "A=zeros(2); A(1.5)=1", "ERR"),
 ("colonne", "A=zeros(3,1); A(2)=4; disp(A')", "0 4 0"),
 ("avec end", "A=[1 2 3]; A(end)=9; disp(A)", "1 2 9"),
]
for name, code, want in CASES:
    got = run(code); ok = got.startswith("ERR") if want == "ERR" else got == want
    print(("OK    " if ok else f"ECHEC ") + name + ("" if ok else f" : {got!r} au lieu de {want!r}"))
    if not ok: bad.append(name)
print(f"{len(bad)} échec(s)" if bad else "écriture sur place : tout est bon"); sys.exit(1 if bad else 0)
