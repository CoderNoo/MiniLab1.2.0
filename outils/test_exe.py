"""Essaie un MiniLab.exe : calculs, graphiques, fichiers, connexion sécurisée, mise à jour et redémarrage."""
import base64
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile

EXE = os.path.abspath(sys.argv[1])
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
temp = tempfile.mkdtemp()
env = dict(os.environ, MINILAB_DATA=os.path.join(temp, "data"), USERPROFILE=temp, HOME=temp)
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
failures = []


def check(label, ok, detail=""):
    print(("OK    " if ok else "ECHEC ") + label + ("" if ok else f"  -> {detail}"), flush=True)
    if not ok:
        failures.append(label)


def wait_for(condition, seconds=90):
    end = time.time() + seconds
    while time.time() < end:
        try:
            value = condition()
            if value:
                return value
        except Exception:
            pass
        time.sleep(0.5)
    raise SystemExit("délai dépassé ; journal : " + journal())


def journal():
    try:
        with open(os.path.join(env["MINILAB_DATA"], "journal.txt"), encoding="utf-8", errors="replace") as f:
            return f.read()[-3000:]
    except OSError:
        return "(vide)"


def address():
    with open(os.path.join(env["MINILAB_DATA"], "instance.json"), encoding="utf-8") as f:
        return json.load(f)["url"]


def call(name, **data):
    base, token = address().split("#")
    request = urllib.request.Request(base + "api/" + name, json.dumps(data).encode(),
                                     {"X-Jeton": token, "X-Fenetre": "essai"})
    with opener.open(request, timeout=60) as r:
        return json.loads(r.read())


def run(code):
    since = call("init")["next"]
    call("run", code=code)
    events = []

    def finished():
        nonlocal since
        reply = call("events", since=since)
        since = reply["next"]
        events.extend(reply["events"])
        return any(e["type"] == "done" for e in events)

    wait_for(finished)
    text = "".join(e["text"] for e in events if e["type"] == "out")
    return text + "".join("ERREUR " + e["message"] for e in events if e["type"] == "error"), events


try:
    subprocess.Popen([os.path.realpath(EXE), "--sans-fenetre"], env=env)
    wait_for(lambda: call("ping")["minilab"])
    start = call("init")
    version = start["version"]
    print("version", version)
    with open(os.path.join(ROOT, "build", "version.txt")) as f:
        built = f.read().strip()
    check("version installée = dernière publiée", version == built, f"{version} / {built}")
    check("dossier d'exemples", os.path.isfile(os.path.join(start["folder"], "demo_bases.m")), start["folder"])
    out, _ = run("A=[4 1;2 3]; x=A\\[1;2]; fprintf('%.2f %d', x(1), sum(sum(magic(4))))")
    check("calcul matriciel", out == "0.10 136", out)
    out, events = run("x=linspace(0,1,20); plot(x,x.^2); title('essai')")
    check("graphique", any(e["type"] == "figure" for e in events), out)
    mat = os.path.join(temp, "essai").replace("\\", "/")
    out, _ = run(f"a=[1 2 3]; save('{mat}', 'a'); clear; load('{mat}'); fprintf('%d', a)")
    check("save / load", out == "123", out)
    out, _ = run("fprintf('%.3f %.3f', integral(@(t) t.^2, 0, 1), fzero(@(t) t^2-2, 1))")
    check("integral / fzero", out == "0.333 1.414", out)
    out, _ = run("cd('" + start["folder"] + "'); demo_bases")
    check("script d'exemple", "5! = 120" in out and "ERREUR" not in out, out[-300:])
    reply = call("update_check")
    check("connexion à GitHub (https)", "version" in reply, reply)

    # une mise à jour d'essai doit remplacer le programme contenu dans l'exe
    app = os.path.join(ROOT, "build", "app")
    package = io.BytesIO()
    with zipfile.ZipFile(package, "w") as z:
        z.writestr("version.json", json.dumps({"version": "99.0.0", "changes": []}))
        for folder in ("minilab", "ui"):
            for name in os.listdir(os.path.join(app, folder)):
                if os.path.isfile(os.path.join(app, folder, name)):
                    z.write(os.path.join(app, folder, name), f"{folder}/{name}")
    reply = call("update_file", data=base64.b64encode(package.getvalue()).decode())
    check("installation d'une mise à jour", reply.get("version") == "99.0.0", reply)
    old = address()
    call("restart")
    time.sleep(3)
    wait_for(lambda: call("ping")["minilab"])
    again = call("init")
    check("redémarrage sur la nouvelle version", again["version"] == "99.0.0", again["version"] + "\n" + journal())
    check("même adresse après redémarrage", address() == old, address())
    check("variables restaurées", any(v["name"] == "notes" for v in again["variables"]), again["variables"])
    out, _ = run("fprintf('%d', 6*7)")
    check("calcul après mise à jour", out == "42", out)
finally:
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/IM", os.path.basename(EXE)], capture_output=True)
    else:
        subprocess.run(["pkill", "-f", "^" + os.path.realpath(EXE)], capture_output=True)

print(f"{len(failures)} échec(s)")
sys.exit(1 if failures else 0)
