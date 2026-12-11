"""Lance tous les tests, un par un, et résume. Usage : python3 tests/tout.py [--sans-navigateur]
Un test réussi se termine par le code 0. --sans-navigateur saute ceux qui pilotent Chromium (Playwright)."""
import glob, os, subprocess, sys, time

ici = os.path.dirname(os.path.abspath(__file__))
sans_navigateur = "--sans-navigateur" in sys.argv
tests = sorted(glob.glob(os.path.join(ici, "test_*.py")))
echecs = []
for path in tests:
    nom = os.path.basename(path)
    if sans_navigateur and "playwright" in open(path, encoding="utf-8").read():
        print(f"SAUTÉ   {nom} (navigateur)")
        continue
    debut = time.time()
    r = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=900, env={**os.environ, "PYTHONUTF8": "1"})
    ok = r.returncode == 0
    print(f"{'OK     ' if ok else 'ÉCHEC  '} {nom} ({time.time() - debut:.0f} s)")
    if not ok:
        echecs.append(nom)
        print("\n".join("    " + l for l in (r.stdout + r.stderr).strip().splitlines()[-12:]))
print(f"\n{len(tests) - len(echecs)} test(s) sur {len(tests)} sans échec" + (f" — à corriger : {', '.join(echecs)}" if echecs else ""))
sys.exit(1 if echecs else 0)
