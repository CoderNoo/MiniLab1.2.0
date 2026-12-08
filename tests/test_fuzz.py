"""Test aléatoire : des programmes valides, abîmés au hasard, ne doivent jamais faire planter MiniLab.
Seules des erreurs MiniLab (MError) ou une interruption sont acceptables ; toute autre exception est un bug."""
import os, random, re, sys, tempfile, threading, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter
from minilab.analyse import MError
import importlib.util
spec = importlib.util.spec_from_file_location("banque", os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_programmes_2.py"))
src = open(spec.origin, encoding="utf-8").read()
ns = {"__file__": spec.origin}
exec(src.split("\nfor ")[0].split("\nbad")[0], ns)          # seulement la liste P
programs = [p[1] for p in ns["P"]]
random.seed(20261208)
TOKENS = ["end", "(", ")", "[", "]", "{", "}", "'", '"', ";", ",", "=", "==", "+", "-", "*", ".^", "'", ":", "@", "...", "%", "function", "if", "while", "for", "1e308", "NaN", "[]", "{}", "x(0)", "zeros(1e12)", "1:0", "\n", " "]

def mutate(text):
    t = list(text)
    for _ in range(random.randint(1, 4)):
        kind = random.random()
        i = random.randrange(len(t) + 1)
        if kind < 0.3 and t:
            del t[min(i, len(t) - 1)]
        elif kind < 0.7:
            t.insert(i, random.choice(TOKENS))
        elif t:
            j = random.randrange(len(t)); t[min(i, len(t) - 1)], t[j] = t[j], t[min(i, len(t) - 1)]
    return "".join(t)

def run(code):
    out = []
    it = Interpreter(write=out.append, read=lambda p: "n")
    it.cwd = tempfile.mkdtemp()
    it.on_clc = lambda: None
    result = {}
    def work():
        try:
            it.run(code)
        except (MError, KeyboardInterrupt):
            pass
        except BaseException as e:                       # tout le reste est un défaut de MiniLab
            result["bug"] = f"{type(e).__name__}: {e}"
    th = threading.Thread(target=work, daemon=True); th.start(); th.join(3)
    if th.is_alive():
        it.stop = True; th.join(3)
        if th.is_alive():
            result["bug"] = "ne s'arrête pas malgré Stop"
    return result.get("bug")

bad, n = [], 0
for base in programs:
    for _ in range(8):
        code = mutate(base); n += 1
        bug = run(code)
        if bug: bad.append((bug, code))
print(f"{n} programmes abîmés essayés")
for bug, code in bad[:10]:
    print("BUG :", bug, "\n  ", code[:200].replace("\n", "\\n"))
print(f"{len(bad)} défaut(s)" if bad else "test aléatoire : aucun plantage")
sys.exit(1 if bad else 0)
