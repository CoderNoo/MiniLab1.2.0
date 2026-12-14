"""Attaques simulées contre le serveur local : mauvais Host (DNS rebinding), absence de jeton, chemins interdits, en-têtes."""
import os, sys, tempfile, threading, http.client, json
os.environ["MINILAB_DATA"] = tempfile.mkdtemp(); os.environ["MINILAB_SANS_FENETRE"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.serveur import make_server
srv, url = make_server([]); threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_port; token = url.split("#")[1]
def req(method, path, host=None, headers=None, body=b""):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    h = {"Host": host or f"127.0.0.1:{port}"}; h.update(headers or {})
    c.request(method, path, body, h); r = c.getresponse(); d = r.read(); return r.status, dict(r.getheaders()), d
bad = []
def check(n, ok):
    print(("OK    " if ok else "ECHEC ") + n)
    if not ok: bad.append(n)
check("page d'accueil servie", req("GET", "/")[0] == 200)
check("Host étranger refusé (DNS rebinding) en GET", req("GET", "/", host="evil.example")[0] == 404)
check("Host étranger refusé en POST même avec jeton", req("POST", "/api/ping", host="evil.example", headers={"X-Jeton": token}, body=b"{}")[0] == 403)
check("requête venant d'un autre site refusée (Fetch Metadata)", req("POST", "/api/ping", headers={"X-Jeton": token, "Sec-Fetch-Site": "cross-site"}, body=b"{}")[0] == 403 and req("GET", "/", headers={"Sec-Fetch-Site": "same-site"})[0] == 404)
check("requête du même site acceptée", req("GET", "/", headers={"Sec-Fetch-Site": "same-origin"})[0] == 200)
check("Trusted Types exigés par la CSP", "require-trusted-types-for 'script'" in req("GET", "/")[1]["Content-Security-Policy"])
check("POST sans jeton refusé", req("POST", "/api/ping", body=b"{}")[0] == 403)
check("POST avec faux jeton refusé", req("POST", "/api/ping", headers={"X-Jeton": "x" * 32}, body=b"{}")[0] == 403)
for p in ("/../minilab/serveur.py", "/minilab/serveur.py", "/%2e%2e/version.json", "/ui/../LICENCE.txt", "/api/init", "/manifest.json"):
    check("GET interdit : " + p, req("GET", p)[0] == 404)
check("POST avec bon jeton accepté", req("POST", "/api/ping", headers={"X-Jeton": token}, body=b"{}")[0] == 200)
check("corps trop volumineux refusé", b"volumineuse" in req("POST", "/api/ping", headers={"X-Jeton": token, "Content-Length": "999999999"}, body=b"")[2])
st, h, _ = req("GET", "/")
for k, v in (("Content-Security-Policy", "frame-ancestors 'none'"), ("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "DENY"), ("Referrer-Policy", "no-referrer")):
    check("en-tête " + k, v in h.get(k, ""))
check("pas de script en ligne autorisé (CSP)", "script-src" not in h["Content-Security-Policy"] and "'unsafe-inline'" not in h["Content-Security-Policy"].split("style-src")[0])
check("le jeton n'est jamais servi dans les pages", token.encode() not in req("GET", "/")[2] and token.encode() not in req("GET", "/app.js")[2])
check("écoute sur 127.0.0.1 seulement", srv.server_address[0] == "127.0.0.1")
sys.exit(1 if bad else 0)
