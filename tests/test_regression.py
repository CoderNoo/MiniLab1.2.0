"""Tests de régression de MiniLab :  python tests/test_regression.py"""
import os
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter
from minilab.analyse import MError

def run(code):
    out = []
    it = Interpreter(write=out.append, read=lambda p: "[1 2 3]")
    try:
        it.run(code)
    except MError as e:
        out.append("ERR " + e.message)
    return "".join(out)

CASES = [
 ("fprintf('%d ', [1 -2 3])", "1 -2 3 "),
 ("a=[1 - 2, 4 -1]; fprintf('%d ',a)", "-1 4 -1 "),
 ("x=1:5; x(end)=[]; x(7)=2; fprintf('%d ',x)", "1 2 3 4 0 0 2 "),
 ("A=magic=1;", "ERR"),
 ("A=[1 2;3 4]; B=A'*A; fprintf('%d ',B(:))", "10 14 14 20 "),
 ("A=[2 1;1 3]; b=[3;5]; x=A\\b; fprintf('%.2f ',x)", "0.80 1.40 "),
 ("s=0; for k=1:10, if mod(k,2)==0, continue; end; s=s+k; end; disp(s)", '    25\n'),
 ("n=0; while true\n n=n+1; if n>3, break, end\nend\nfprintf('%d',n)", "4"),
 ("f=@(x) x.^2+1; disp(f(3))", '    10\n'),
 ("function r=fact(n)\nif n<=1\n r=1;\nelse\n r=n*fact(n-1);\nend\nend\ndisp(fact(5))", None),
 ("fprintf('%d',fact(5))\nfunction r=fact(n)\nif n<=1\n r=1;\nelse\n r=n*fact(n-1);\nend\nend", "120"),
 ("[m,i]=max([3 9 2]); fprintf('%d %d',m,i)", "9 2"),
 ("s.nom='Ana'; s.age=20; fprintf('%s %d',s.nom,s.age)", "Ana 20"),
 ("c={1,'abc',[1 2]}; fprintf('%s %d',c{2},numel(c))", "abc 3"),
 ("switch 'b'\ncase 'a'\n disp(1)\ncase {'b','c'}\n fprintf('ok')\notherwise\n disp(0)\nend", "ok"),
 ("try, error('x %d',4), catch err, fprintf(err.message), end", "x 4"),
 ("M=zeros(2); M(2,:)=[5 6]; M(:,3)=[1;2]; fprintf('%d ',M)", "0 5 0 6 1 2 "),
 ("x=[1 2 3 4]; fprintf('%d ',x(x>2))", "3 4 "),
 ("v=input('n? '); fprintf('%d',sum(v))", "6"),
 ("x = 3", '\nx =\n\n     3\n\n'),
 ("t=true; z=3+2i; w=z'; fprintf('%d %d', real(w), imag(w))", "3 -2"),
 ("x=[1 2]'; y=[x' 3]; fprintf('%d',y)", "123"),
 ("disp(['a' 'b' num2str(3.5)])", "ab3.5\n"),
 ("sinn(2)", "ERR Fonction ou variable « sinn » non reconnue. Vouliez-vous dire : sin"),
 ("a=[1 2 3]; a(5)", "ERR L'indice 5"),
 ("a=[1 2]*[3 4]", "ERR Produit matriciel"),
 ("if 1\n disp(1)", "ERR Bloc non terminé"),
 ("x = (1+2", "ERR « ( » n'a pas"),
 ("x=linspace(0,1,5); y=x.^2; plot(x,y,'r--o'); hold on; grid on; xlabel('x'); legend('a'); close all; fprintf('ok')", "ok"),
 ("p=[1 -3 2]; r=sort(roots(p)); fprintf('%g ',r)", "1 2 "),
 ("x=10; x(2,2)=1; disp(size(x))", "     2     2\n"),
 ("c=cell(1,2); c{2}=5; s.v(3)=1; fprintf('%d',c{2}, numel(s.v))", "53"),
 ("fprintf('%.4f', integral(@(x) x.^2, 0, 1))", "0.3333"),
 ("[r,c]=size(ones(2,3)); fprintf('%d%d',r,c)", "23"),
 ("a = 5; a'", '\nans =\n\n     5\n\n'),
 ("x=2; y=-x^2; z=2^-1; fprintf('%g %g',y,z)", "-4 0.5"),
 ("v=[1,2,3]; v(2)=[]; fprintf('%d',v(end-1:end))", "13"),
 ("%{\nbloc\n%}\nfprintf('%d', ...\n 7) % fin", "7"),
 ("format long\nx=pi", '\nx =\n\n   3.141592653589793\n\n'),
 ("A=eye(3)", "\nA =\n"),
 ("whos", "Nom"),
 ("help sin", "  sin — "),
 ("c=cell(2); c{2,1}=7; d=c(2,1); c(3,3)=d; fprintf('%d',c{3,3},c{2,1})", "77"),
 ("c={}; c{3}='ab'; fprintf('%s%d',c{3},numel(c))", "ab3"),
]
bad = 0
for code, expected in CASES:
    got = run(code)
    if expected is not None and not got.startswith(expected):
        bad += 1; print(repr(code), "\n   got", repr(got), "\n   exp", repr(expected))
print(len(CASES), "cas,", bad, "échecs")

# ---- sécurité et fichiers
from minilab import donnees, maj, seance


def expect(label, condition):
    global bad
    if not condition:
        bad += 1
        print("échec :", label)


with tempfile.TemporaryDirectory() as folder:
    os.environ["MINILAB_DATA"] = os.path.join(folder, "donnees")
    answers = []
    it = Interpreter(write=lambda t: None, read=lambda p: answers.pop(0))
    it.cwd = folder
    path = os.path.join(folder, "a.mat")
    open(path, "wb").write(b"ancien")
    answers.append("n")
    it.run("x=1; save a")
    expect("save refusé garde le fichier", open(path, "rb").read() == b"ancien")
    answers.append("o")
    it.run("save a")
    expect("save accepté remplace", open(path, "rb").read() != b"ancien")
    it.run("x=2; save a")                          # plus de question dans la même séance
    it.run("clear; load a; y=x+1")
    expect("load relit la nouvelle valeur", float(it.base.vars["y"][0, 0]) == 3)
    donnees.save("reglages.json", {"maj_url": "https://exemple.invalid/m.json", "schema": 2})
    expect("source de mise à jour imposée", donnees.settings()["maj_url"] == donnees.UPDATE_URL)

with tempfile.TemporaryDirectory() as folder:
    os.environ["MINILAB_DATA"] = os.path.join(folder, "d")
    home, os.environ["HOME"] = os.environ.get("HOME", ""), folder
    donnees.save("seance.json", {"console": ["secret"], "tabs": []})
    donnees.save("brouillons.json", ["ancien"])
    donnees.forget_history()
    donnees.drop_obsolete()
    os.environ["HOME"] = home
    expect("console effacée", donnees.load("seance.json", {})["console"] == [])
    expect("anciens brouillons effacés", donnees.load("brouillons.json", None) is None)
    out = []
    it = Interpreter(write=out.append, read=lambda p: "")
    it.cwd = folder
    open(os.path.join(folder, "disp.m"), "w").write("function disp(x)\nend\n")
    it.run("disp(1); disp(2)")
    expect("remplacement signalé une fois", "".join(out).count("remplace la fonction disp") == 1)

import io
import zipfile
package = io.BytesIO()
with zipfile.ZipFile(package, "w") as z:
    z.writestr("version.json", '{"version": "9.9.9"}')
try:
    maj.install(package.getvalue(), "9.9.8")
    expect("version différente refusée", False)
except ValueError as e:
    expect("version différente refusée", "annoncée" in str(e))

base = donnees.UPDATE_URL
expect("fichier officiel", maj.official_file(base, base.replace("manifest.json", "a.zip")))
for other in ("https://exemple.invalid/a.zip", "https://raw.githubusercontent.com/Autre/depot/main/a.zip",
              base.replace("manifest.json", "../../../Autre/a.zip")):
    expect("adresse refusée " + other, not maj.official_file(base, other))
expect("redirection GitHub", maj.official_redirect(base, "https://objects.githubusercontent.com/x"))
expect("redirection étrangère", not maj.official_redirect(base, "https://githubusercontent.com.exemple.invalid/x"))
report = seance.anonymize("Erreur C:\\Mes Documents\\td.m « secret » a@b.ht 'mot'")
expect("rapport anonymisé", not any(w in report for w in ("Documents", "secret", "a@b", "mot")))

print("Sécurité et fichiers :", "tout est bon" if not bad else f"{bad} échec(s)")
sys.exit(1 if bad else 0)

