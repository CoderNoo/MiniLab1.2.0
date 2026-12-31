"""Rapports de panne : rien de personnel, rien sans accord, rien d'exécuté au retour."""
import json, os, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab import donnees, pdf, rapports  # noqa: E402

bad = []
def check(nom, ok, detail=""):
    print(("OK    " if ok else "ECHEC ") + nom + ("" if ok else f"  [{detail}]"))
    if not ok: bad.append(nom)

def panne():
    try:
        pdf.lignes([("texte", None, "secret_de_Jean")]).__next__()
    except Exception as e:
        return e

e = panne(); rapports.capturer(e); rapports.capturer(e)
liste = rapports.lire(); r = liste[0]["rapport"]; texte = json.dumps(liste)
check("panne notée une fois, comptée deux", len(liste) == 1 and liste[0]["fois"] == 2, liste)
check("l'endroit du code de MiniLab est indiqué", r["cadres"] and r["cadres"][-1]["fichier"] == "minilab/pdf.py", r)
check("ni message, ni donnée, ni chemin personnel", "secret_de_Jean" not in texte and os.path.expanduser("~") not in texte and "test_rapports" not in texte, texte)
check("la ligne en cause est relue dans le programme", "blocs" in rapports.apercu()[0]["lignes"][-1], rapports.apercu()[0]["lignes"])
rapports.capturer_fenetre("TypeError", "http://127.0.0.1:1/app.js", 12)
rapports.capturer_fenetre("x y; rm", "C:/Users/Jean/mon.js", 1)
check("panne de la fenêtre : seul un fichier de MiniLab est retenu", [x["rapport"]["cadres"][-1]["fichier"] for x in rapports.lire()][1:] == ["ui/app.js"])

recus = []
class Serveur(BaseHTTPRequestHandler):
    code = 201
    def log_message(self, *a): pass
    def do_POST(self):
        recus.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.send_response(self.code); self.send_header("Location", "http://127.0.0.1:1/ailleurs"); self.end_headers()
        self.wfile.write(b'{"code": "import os"}')
s = HTTPServer(("127.0.0.1", 0), Serveur); threading.Thread(target=s.serve_forever, daemon=True).start()
os.environ["MINILAB_RAPPORT_URL"] = f"http://127.0.0.1:{s.server_port}/api/rapport"
check("mode fantôme ou examen : rien ne part", rapports.envoyer(True) == 0 and not recus)
Serveur.code = 302
check("redirection refusée", rapports.envoyer() == 0 and len(rapports.en_attente()) == 2)
Serveur.code = 500; rapports.envoyer()
check("serveur en panne : on réessaiera", len(rapports.en_attente()) == 2)
Serveur.code = 201; recus.clear()
check("envoi des rapports en attente", rapports.envoyer() == 2 and not rapports.en_attente() and len(recus) == 2)
check("exactement ce qui était affiché", recus[0] == r)
check("adresse d'essai limitée à ce PC", (os.environ.update(MINILAB_RAPPORT_URL="https://exemple.com/") or rapports.adresse()) == rapports.ADRESSE)
check("réglage par défaut : demander", donnees.settings()["rapports"] == "demander")
rapports.effacer()
check("tout effacer", rapports.lire() == [])
open(os.path.join(donnees.folder(), rapports.NATIF), "w").write('Fatal Python error: Segmentation fault\n\n  File "/x/minilab/pdf.py", line 3 in ecrire\n')
rapports.installer()
check("arrêt brutal de la séance précédente signalé", rapports.lire()[-1]["rapport"]["genre"] == "PanneNative" and rapports.lire()[-1]["rapport"]["cadres"][0]["ligne"] == 3)
# message écrit par l'utilisateur
brut = "Le graphique reste vide. Fichier C:\\Users\\Jean Dupont\\secret.m, écrivez à jean@exemple.com, l'éditeur n'a rien dit."
m = rapports.message(brut)
check("message : chemin et adresse masqués, apostrophes gardées", "Dupont" not in m["message"] and "jean@" not in m["message"] and "Le graphique reste vide." in m["message"])
check("message : sans la case, aucune information sur le système", rapports.message("Un problème assez long", False)["systeme"] == "")
for mauvais in ("court", "x" * 1600):
    try:
        rapports.message(mauvais); check("message refusé " + mauvais[:5], False)
    except ValueError:
        pass
try:
    rapports.envoyer_message(m, True); check("message : rien en mode fantôme", False)
except ValueError:
    pass
os.environ["MINILAB_RAPPORT_URL"] = f"http://127.0.0.1:{s.server_port}/api/rapport"
Serveur.code = 201; avant = len(recus)
check("message envoyé, référence rendue", len(rapports.envoyer_message(m)) == 16 and len(recus) == avant + 1)
try:
    rapports.envoyer_message(m); check("un message par minute", False)
except ValueError:
    pass
s.shutdown()
print(bad if bad else "rapports : tout est bon")
sys.exit(1 if bad else 0)
