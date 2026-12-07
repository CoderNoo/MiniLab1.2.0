"""Fonctions écrites par l'utilisateur : noms proches de fonctions MiniLab, autres onglets, imbriquées, avertissements."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
from minilab.interpreteur import Interpreter
from minilab import conseils, serveur

def run(it, code, name=None):
    out = []; it.write = out.append
    try: it.run(code, name)
    except Exception as e: out.append("ERR " + getattr(e, "message", str(e)))
    return " ".join("".join(out).split())

it = Interpreter(write=lambda t: None, read=lambda p: "")
FUNC = "function r = maximum(v)\n  r = v(1);\n  for k = 2:numel(v), if v(k) > r, r = v(k); end, end\nend\n"
# 1. un fichier ne contenant que la fonction, exécuté puis appelé depuis la console (cas « maximum » / « maxf »)
assert "chargée" in run(it, FUNC, "maximum.m")
assert run(it, "disp(maximum([3 9 2]))") == "9"
assert run(it, "disp(maxf([1 5]))").startswith("ERR") and "Vouliez-vous dire" in run(it, "maxf(1)")
# 2. fonction écrite dans un AUTRE onglet : pas d'avertissement, et l'exécution la trouve
s = serveur.Session(tempfile.mkdtemp())
libs = [{"name": "maximum.m", "content": FUNC}, {"name": "maxf.m", "content": "function m = maxf(a)\n m = max(a);\nend"}]
script = "x = maximum([4 7 1]);\ny = maxf([2 8]);\ndisp([x y])"
assert conseils.check(s.it, script, None) and "maximum" in conseils.check(s.it, script, None)[0]["message"]
assert conseils.check(s.it, script, None, s.lib_functions(libs)) == []
s.load_libs(libs)
assert run(s.it, script) == "7 8"
# 3. fonctions imbriquées et sans « end »
assert run(Interpreter(write=lambda t: None, read=lambda p: ""), "function r=a(v)\n function q=b(z), q=z*2; end\n r=b(v);\nend\ndisp(a(3))") == "6"
assert run(Interpreter(write=lambda t: None, read=lambda p: ""), "disp(a(3))\nfunction r=a(v)\nr=b(v);\nfunction q=b(z)\nq=z*2;\n") == "6"
# 4. avertissements sur les appels et les sorties
def warns(code): return [p["message"] for p in conseils.check(it, code, None)]
assert any("au plus" in m for m in warns("function r=f(a)\n r=a;\nend\ndisp(f(1,2))"))
assert any("ne retourne que" in m for m in warns("function r=f(a)\n r=a;\nend\n[a,b]=f(1);"))
assert any("ne donne jamais" in m for m in warns("function r=f(a)\n x=a;\nend\n"))
assert any("aussi une fonction" in m for m in warns("max = 3;\ndisp(max)"))
assert warns("function [a,b]=g(x,varargin)\n a=x;b=2;\nend\n[p,q]=g(1,2,3);") == []
assert warns("for i=1:3, end\ntry, error('x'), catch e, end") == []
# 5. strvcat
assert run(it, "disp(size(strvcat('ab','','cde')))") == "2 3"
print("fonctions de l'utilisateur et détection d'erreurs : OK")
