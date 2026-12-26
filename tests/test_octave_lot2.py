"""Valeurs de référence des fonctions ajoutées (lot 2 de la 1.3.4), relevées avec GNU Octave."""
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter  # noqa: E402

ICI = os.path.dirname(os.path.abspath(__file__))
REFERENCES = os.path.join(ICI, "reference_octave.json")
CAS = [
    "acotd([1 2 -3])", "acscd([1 2])", "asecd([1 2])", "erfcx([0.5 2])",
    "betaincinv(0.3, 2, 3)", "gammaincinv(0.4, 2)", "legendre(2, [0 0.5])",
    "full(sparse([1 2 2], [1 3 3], [4 5 6]))", "full(sparse([1 2], [1 2], [7 8], 3, 3))", "full(speye(2, 3))",
    "full(spones([0 3; 2 0]))", "full(spdiags([1 2 3; 4 5 6; 7 8 9], -1:1, 3, 3))",
    "pcg([4 1; 1 3], [1; 2])", "gmres([4 1; 2 3], [1; 2])", "bicgstab([4 1; 2 3], [1; 2])",
    "eigs([2 0 0; 0 5 0; 0 0 1], 2)", "svds([3 0; 0 4], 2)", "sylvester([1 0; 0 2], [3 0; 0 4], [1 1; 1 1])",
    "lscov([1 1; 1 2; 1 3], [1; 2; 2])", "lscov([1 1; 1 2; 1 3], [1; 2; 2], [1; 2; 1])", "isdefinite([2 1; 1 2])",
    "complex([1 2], [3 4])", "transpose([1 2; 3 4])", "ctranspose([1+2i 3])",     "cplxpair([3 1-2i 1+2i])", "convn([1 2; 3 4], [1 1])", "convn([1 2 3; 4 5 6], [1 0; 0 1], 'same')", "real(fftn([1 2; 3 4]))",
    "bitget(10, 1:4)", "bitset(10, 1)", "bitcmp(uint8(5))",
    "del2([1 4 9 16 25])", "del2(magic(4))", "divergence([1 2 3; 4 5 7; 1 0 2], [2 1 0; 1 3 1; 5 2 2])",
    "curl([1 2 3; 4 5 7; 1 0 2], [2 1 0; 1 3 1; 5 2 2])", "interpft([1 2 3 2], 8)",
    "integral3(@(x,y,z) x.*y.*z, 0, 1, 0, 2, 0, 3)",
    "ppval(mkpp([0 1 2], [1 0; 2 1]), [0.5 1.5])", "polyeig([2 0; 0 3], [-1 0; 0 -1])",
    "inpolygon([0.5 2], [0.5 0.5], [0 1 1 0], [0 0 1 1])", "rectint([0 0 2 2], [1 1 2 2])", "rotz(90)", "rotx(30)", "roty(45)",
    "center([1 2 6])", "spearman([1 2 3 4]', [1 4 9 7]')", "kendall([1 2 3 4]', [1 3 2 4]')",
    "rgb2hsv([0.2 0.4 0.6])", "hsv2rgb([0.5 0.5 0.5])",
]
# formes que Matlab accepte mais pas Octave : valeurs attendues données à la main
MATLAB = {"g = rgb2gray([1 0 0; 0 1 0]); disp(round(g(:,3)'*1e4))": [2989, 5870], "[a, b] = residue([1 3], [1 3 2]); disp(a')": [-1, 2], "[a, b, c] = residue([1 0 0], [1 -2 1]); disp(a')": [2, 1]}


def valeurs(texte):
    return [float(x) for x in texte.split("@")[-1].split()]


def minilab(code):
    out = []
    Interpreter(write=out.append).run(code)
    return "".join(out)


def script(cas):
    return f"v = {cas}; v = double(v); fprintf('\\n@ '); fprintf('%.12g ', real(v(:)), imag(v(:)));"


if "--relever" in sys.argv:                      # à lancer sur une machine qui a Octave
    refs = {}
    for cas in CAS:
        r = subprocess.run([shutil.which("octave-cli"), "--no-gui", "-q", "--eval", script(cas)], capture_output=True, text=True)
        if r.returncode:
            print("Octave ne sait pas :", cas, r.stderr.strip().splitlines()[-1][:120])
            continue
        refs[cas] = valeurs(r.stdout)
    with open(REFERENCES, "w", encoding="utf-8") as f:
        json.dump(refs, f, indent=0)

with open(REFERENCES, encoding="utf-8") as f:
    refs = json.load(f)
ecarts = []
for cas, attendu in refs.items():
    try:
        obtenu = valeurs(minilab(script(cas)))
        tolerance = 1e-5 if cas.startswith(("pcg", "gmres", "bicg", "integral")) else 1e-8
        if len(obtenu) != len(attendu) or any(abs(x - y) > tolerance * max(1, abs(y)) for x, y in zip(obtenu, attendu)):
            ecarts.append((cas, attendu, obtenu))
    except Exception as erreur:
        ecarts.append((cas, attendu, f"{type(erreur).__name__}: {erreur}"))
for code, attendu in MATLAB.items():
    obtenu = valeurs(minilab(code))
    if len(obtenu) != len(attendu) or any(abs(x - y) > 1e-8 for x, y in zip(obtenu, attendu)):
        ecarts.append((code, attendu, obtenu))
for e in ecarts:
    print("ÉCART", e[0], "\n   Octave :", e[1], "\n   MiniLab:", e[2])
print(f"{len(refs) + len(MATLAB) - len(ecarts)}/{len(refs) + len(MATLAB)} résultats identiques")
sys.exit(1 if ecarts else 0)
