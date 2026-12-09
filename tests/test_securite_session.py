"""Filet de sécurité : limite de temps, erreur interne lisible, mode sans échec."""
import os, sys, tempfile, time
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
os.environ["MINILAB_SANS_FENETRE"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab import donnees, serveur

bad = []
def check(name, ok):
    print(("OK    " if ok else "ECHEC ") + name)
    if not ok: bad.append(name)

def wait(s, t=15):
    end = time.time() + t
    while s.busy and time.time() < end: time.sleep(0.05)
    return not s.busy

def errors(s, n): return [e for e in s.events[n:] if e["type"] == "error"]

donnees.save("reglages.json", {"limite_temps": 1})
s = serveur.Session(tempfile.mkdtemp())
check("réglage limite_temps lu", s.settings["limite_temps"] == 1)
n = s.total(); t0 = time.time()
s.run("x = 0; while true, x = x + 1; end"); ok = wait(s)
e = errors(s, n)
check("boucle infinie arrêtée par la limite", ok and time.time() - t0 < 6 and e and "Temps maximal" in e[0]["message"])
n = s.total(); s.run("disp(1)"); wait(s)
check("le programme suivant fonctionne (pas de minuteur résiduel)", not errors(s, n))
donnees.save("reglages.json", {"limite_temps": -5})
check("valeur absurde → pas de limite", donnees.settings()["limite_temps"] == 0)
donnees.save("reglages.json", {"limite_temps": 0})
s.settings = donnees.settings()
# erreur interne
s.it.run = lambda *a, **k: (_ for _ in ()).throw(ZeroDivisionError("boum"))
n = s.total(); s.run("x=1"); wait(s)
e = errors(s, n)
check("erreur interne : message clair, application vivante", e and "Erreur interne de MiniLab" in e[0]["message"] and not s.busy)
# mode examen : ni aide ni suggestions
donnees.save("reglages.json", {"examen": True, "schema": 3, "langue": "fr"})
s = serveur.Session(tempfile.mkdtemp())
n = s.total(); s.run("help sin"); wait(s)
check("examen : help refusé", bool(errors(s, n)))
n = s.total(); s.run("sinn(1)"); wait(s)
e = errors(s, n)
check("examen : pas de « Vouliez-vous dire »", bool(e) and "Vouliez-vous" not in str(e[0]))
donnees.save("reglages.json", {"examen": False, "schema": 3, "langue": "fr"})
s = serveur.Session(tempfile.mkdtemp())
n = s.total(); s.run("sinn(1)"); wait(s)
e = errors(s, n)
check("hors examen : suggestion présente", bool(e) and "Vouliez-vous" in str(e[0]))
# mode sans échec
sys.argv.append("--securise"); before = os.environ["MINILAB_DATA"]
donnees.save("reglages.json", {"theme": "sombre"})
srv, url = serveur.make_server([]); srv.server_close()
after = os.environ["MINILAB_DATA"]
check("mode sans échec : données temporaires vides", after != before and donnees.settings()["theme"] == "clair")
sys.argv.remove("--securise")
print(f"{len(bad)} échec(s)" if bad else "sécurité de session : tout est bon"); sys.exit(1 if bad else 0)
