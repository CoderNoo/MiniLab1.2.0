"""Débogueur : points d'arrêt, pas à pas, variables locales, arrêt."""
import os, sys, threading, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from minilab.interpreteur import Interpreter
from minilab.debogueur import Debugger

CODE = """x = 1;
function r = double_it(v)
  r = v * 2;
  r = r + 0;
end
y = double_it(x);
z = y + 1;
disp(z)
"""
def run_quiet(it, script):
    try: it.run(script, "t.m")
    except KeyboardInterrupt: pass

def session(breaks, script, first=False):
    events, out = [], []
    it = Interpreter(write=out.append, read=lambda p: "")
    dbg = Debugger(lambda t, **k: events.append((t, k)), breaks, first)
    it.debug = dbg
    t = threading.Thread(target=lambda: run_quiet(it, script), daemon=True); t.start()
    def wait(n):
        import time
        for _ in range(100):
            if len([e for e in events if e[0] == "debug"]) >= n or not t.is_alive(): return
            time.sleep(0.05)
    return it, dbg, events, out, t, wait

# point d'arrêt dans la fonction : variables locales, pile, puis continuer
it, dbg, ev, out, t, wait = session({3}, CODE)
wait(1); e = [k for n, k in ev if n == "debug"][0]
assert e["line"] == 3 and e["stack"][-1] == "double_it" and {"v"} <= {r["name"] for r in e["vars"]}, e
dbg.send("continue"); t.join(3); assert not t.is_alive() and "".join(out).strip() == "3"

# pas à pas : on avance ligne par ligne ; « over » ne descend pas dans la fonction
it, dbg, ev, out, t, wait = session(set(), CODE, first=True)
lines = []
for n in range(1, 8):
    wait(n)
    d = [k for nn, k in ev if nn == "debug"]
    if len(d) < n: break
    lines.append(d[-1]["line"]); dbg.send("over")
t.join(3)
assert lines == [1, 6, 7, 8], lines
# « step » entre dans la fonction, « out » en ressort
it, dbg, ev, out, t, wait = session({6}, CODE)
wait(1); dbg.send("step"); wait(2)
assert [k for n, k in ev if n == "debug"][-1]["line"] == 3
dbg.send("out"); wait(3)
assert [k for n, k in ev if n == "debug"][-1]["line"] == 7
dbg.send("continue"); t.join(3)
# arrêt demandé
it, dbg, ev, out, t, wait = session({1}, CODE)
wait(1); dbg.send("stop"); t.join(3); assert not t.is_alive()
# code d'un autre fichier : pas de pause
d = tempfile.mkdtemp(); open(os.path.join(d, "autre.m"), "w").write("q = 5;\nw = q + 1;\n")
it = Interpreter(write=lambda t: None, read=lambda p: ""); it.cwd = d
ev = []; it.debug = Debugger(lambda t, **k: ev.append(k), {1, 2})
for _ in range(2): it.debug.send("continue")
it.run("autre\na = 1;\n", "t.m")
assert [k["line"] for k in ev] == [1, 2], ev       # seules les lignes de t.m, jamais celles de autre.m
print("débogueur : OK")
