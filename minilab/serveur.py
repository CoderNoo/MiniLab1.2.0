"""Petit serveur local (127.0.0.1 uniquement) qui relie l'interface à l'interpréteur."""
import base64
import json
import os
import queue
import secrets
import shutil
import string
import sys
import threading
import time
import traceback
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

from . import donnees, maj
from .conseils import advice, check
from .analyse import MError, KEYWORDS
from .interpreteur import Interpreter
from .fonctions import HELP
from .valeurs import display, summary, size_of, class_of

UI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ui")
EXAMPLES = os.path.join(os.path.dirname(UI), "exemples")


def read_text(path):
    with open(path, "rb") as f:
        data = f.read(2_000_000)
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


class Session:
    def __init__(self, folder):
        self.events, self.cond = [], threading.Condition()
        self.files_to_open = []
        self.answers = queue.Queue()
        self.busy = False
        self.lock = threading.Lock()
        self.output_size = 0
        self.it = Interpreter(write=self.write, read=self.ask)
        self.it.cwd = folder
        self.it.on_clc = lambda: self.emit("clc")
        self.it.on_edit = lambda path: self.emit("edit", path=path)
        self.variables = []
        self.dropped = 0
        self.settings = donnees.settings()
        self.it.long = self.settings["format"] == "long"
        history = donnees.load("historique.json", None)
        if history is None:                       # reprise de l'historique de la version 1.0
            try:
                with open(os.path.join(os.path.expanduser("~"), ".minilab_historique.json"),
                          encoding="utf-8") as f:
                    history = json.load(f)
            except (OSError, ValueError):
                history = []
        self.history = [str(x) for x in history][-500:] if isinstance(history, list) else []

    def emit(self, kind, **data):
        with self.cond:
            self.events.append({"type": kind, **data})
            self.cond.notify_all()

    def write(self, text):
        self.output_size += len(text)
        if self.output_size > 1_000_000:
            raise MError("Affichage trop volumineux : exécution interrompue (boucle sans fin ?).")
        self.emit("out", text=text)

    def ask(self, prompt):
        self.emit("input", prompt=prompt)
        while True:
            if self.it.stop:
                raise KeyboardInterrupt
            try:
                return self.answers.get(timeout=0.1)
            except queue.Empty:
                pass

    def total(self):
        return self.dropped + len(self.events)

    def since(self, n):
        with self.cond:
            if self.total() <= n:
                self.cond.wait(timeout=20)
            result = {"events": self.events[max(n - self.dropped, 0):], "next": self.total()}
            extra = len(self.events) - 5000       # ne pas garder indéfiniment les anciens messages
            if extra > 0:
                del self.events[:extra]
                self.dropped += extra
            return result

    def describe(self, e, code, filename):
        """Tout ce qu'il faut pour expliquer une erreur : quoi, pourquoi, où."""
        where = e.file or filename
        text = ""
        if e.line:
            source = code
            if where and where != filename:
                try:
                    source = read_text(os.path.join(self.it.cwd, where))
                except OSError:
                    source = ""
            lines = source.split("\n")
            if 0 < e.line <= len(lines):
                text = lines[e.line - 1].rstrip()
        calls = list(e.calls)
        return {"message": e.message, "file": where, "line": e.line, "col": e.col, "source": text,
                "advice": advice(e.message), "fix": e.fix, "calls": calls, "command": None if filename else code}

    def snapshot(self):
        rows = []
        for name, v in sorted(self.it.base.vars.items(), key=lambda kv: kv[0].lower()):
            s = size_of(v)
            rows.append({"name": name, "value": summary(v, self.it.long)[:80],
                         "size": f"{s[0]}x{s[1]}", "class": class_of(v)})
        self.variables = rows
        return rows

    def run(self, code, filename=None, record=False):
        with self.lock:
            if self.busy:
                return False
            self.busy = True
        if record and code.strip():
            self.history = (self.history + [code])[-500:]
            if self.settings["historique"]:
                try:
                    donnees.save("historique.json", self.history)
                except OSError:
                    traceback.print_exc()
        while not self.answers.empty():
            self.answers.get()
        self.output_size = 0
        threading.Thread(target=self._work, args=(code, filename), daemon=True).start()
        return True

    def _work(self, code, filename):
        try:
            self.it.run(code, filename)
        except MError as e:
            self.emit("error", **self.describe(e, code, filename))
        except KeyboardInterrupt:
            self.emit("error", message="Exécution interrompue par l'utilisateur.", file=None, line=None)
        except Exception as e:
            traceback.print_exc()
            self.emit("error", message=f"Erreur interne : {e}", file=None, line=None)
        finally:
            try:
                for n, png in self.it.figures.render():
                    self.emit("figure", number=n, png=png)
                self.emit("figures", open=sorted(self.it.figures.figs))
            except Exception as e:
                self.emit("error", message=f"Erreur graphique : {e}", file=None, line=None)
                self.it.figures.close("all")
            try:
                variables = self.snapshot()
            except Exception:
                traceback.print_exc()
                variables = []
            finally:
                self.busy = False
            self.emit("done", variables=variables, folder=self.it.cwd)

    # ------------------------------------------------------------ requêtes
    def api(self, name, d):
        it = self.it
        if name == "init":
            functions = {k: {"usage": u, "doc": doc} for k, (u, doc) in HELP.items()}
            return {"functions": functions, "keywords": sorted(KEYWORDS), "history": self.history,
                    "variables": self.variables, "folder": it.cwd, "next": self.total(),
                    "busy": self.busy, "settings": self.settings, "version": maj.current(),
                    "data": donnees.folder(), "drafts": donnees.load("brouillons.json", []),
                    "tabs": donnees.load("onglets.json", {}), "windows": os.name == "nt",
                    "files": self.files_to_open, "places": places()}
        if name == "events":
            return self.since(int(d.get("since", 0)))
        if name == "run":
            return {"ok": self.run(d["code"], d.get("file"), d.get("record", False))}
        if name == "input":
            self.answers.put(str(d.get("text", "")))
            return {"ok": True}
        if name == "stop":
            if self.busy:
                it.stop = True
            return {"ok": True}
        if name == "list":
            folder = self.path(d.get("folder") or it.cwd)
            if not os.path.isdir(folder):
                raise ValueError(f"Dossier introuvable : {folder}")
            dirs, files = [], []
            try:
                with os.scandir(folder) as entries:
                    for e in entries:
                        if e.name.startswith((".", "$")):
                            continue
                        try:
                            if e.is_dir():
                                dirs.append(e.name)
                            elif e.name.lower().endswith(".m"):
                                files.append(e.name)
                        except OSError:
                            pass
            except PermissionError:
                raise ValueError(f"Accès refusé à ce dossier : {folder}")
            return {"folder": folder, "parent": os.path.dirname(folder),
                    "dirs": sorted(dirs, key=str.lower), "files": sorted(files, key=str.lower)}
        if name == "resolve":
            path = self.path(d["path"], d.get("base"))
            kind = "dir" if os.path.isdir(path) else "file" if os.path.isfile(path) else "none"
            return {"path": path, "kind": kind, "parent": os.path.dirname(path),
                    "parent_ok": os.path.isdir(os.path.dirname(path))}
        if name == "mkdir":
            path = self.path(d["name"], d["folder"])
            os.makedirs(path, exist_ok=False)
            return {"path": path}
        if name == "chdir":
            folder = self.path(d["folder"])
            if not os.path.isdir(folder):
                raise ValueError(f"Dossier introuvable : {folder}")
            it.cwd = folder
            return {"folder": folder}
        if name == "open":
            path = self.path(d["path"])
            if not path.lower().endswith(".m"):
                raise ValueError("MiniLab ouvre uniquement les fichiers .m")
            if os.path.getsize(path) > 2_000_000:
                raise ValueError("Fichier trop volumineux (plus de 2 Mo).")
            return {"path": path, "content": read_text(path)}
        if name == "save":
            path = self.path(d["path"])
            if not path.lower().endswith(".m"):
                raise ValueError("Seuls les fichiers .m peuvent être enregistrés.")
            if d.get("new") and os.path.exists(path):
                return {"exists": True}
            if not os.path.isdir(os.path.dirname(path)):
                raise ValueError(f"Le dossier n'existe pas : {os.path.dirname(path)}")
            # écriture en deux temps : une coupure de courant ne détruit pas l'ancien fichier
            with open(path + ".tmp", "w", encoding="utf-8", newline="") as f:
                f.write(d["content"])
            os.replace(path + ".tmp", path)
            return {"path": path}
        if name == "check":
            return {"problems": check(it, str(d["code"]), d.get("path"))}
        if name == "tabs":
            donnees.save("onglets.json", {"open": d["open"], "recent": d["recent"]})
            return {"ok": True}
        if name == "associate":
            associate()
            return {"ok": True}
        if name == "drafts":
            donnees.save("brouillons.json", d["drafts"])
            return {"ok": True}
        if name == "settings":
            self.settings = donnees.settings(d["settings"])
            it.long = self.settings["format"] == "long"
            if not self.settings["historique"]:
                donnees.remove("historique.json")
            return {"settings": self.settings}
        if name == "update_check":
            return maj.check(self.settings["maj_url"])
        if name == "update_online":
            return {"version": maj.install_online(self.settings["maj_url"])}
        if name == "update_file":
            return {"version": maj.install(base64.b64decode(d["data"]))}
        if name == "update_restore":
            maj.restore()
            return {"ok": True}
        if name == "variable":
            v = it.base.vars.get(d["name"])
            return {"text": "" if v is None else display(v, d["name"], it.long)}
        if name == "clear_history":
            self.history = []
            donnees.save("historique.json", [])
            return {"ok": True}
        raise ValueError("Requête inconnue.")

    def path(self, text, base=None):
        """Accepte un chemin collé depuis l'explorateur : guillemets, ~, %USERPROFILE%, relatif."""
        text = str(text).strip().strip('"').strip()
        if not text:
            raise ValueError("Chemin vide.")
        text = os.path.expanduser(os.path.expandvars(text))
        if os.name == "nt" and len(text) == 2 and text[1] == ":":
            text += "\\"
        return os.path.abspath(os.path.join(base or self.it.cwd, text))


def places():
    """Raccourcis proposés dans la fenêtre Ouvrir / Enregistrer."""
    home = os.path.expanduser("~")
    result = [["Dossier personnel", home]]
    for label, names in (("Documents", ["Documents", "OneDrive/Documents"]),
                         ("Bureau", ["Desktop", "OneDrive/Desktop", "OneDrive/Bureau", "Bureau"]),
                         ("Téléchargements", ["Downloads", "Téléchargements"])):
        for n in names:
            if os.path.isdir(os.path.join(home, n)):
                result.append([label, os.path.join(home, n)])
                break
    if os.name == "nt":
        result += [[f"{c}:", f"{c}:\\"] for c in string.ascii_uppercase if os.path.exists(f"{c}:\\")]
    return result


def associate():
    """Propose MiniLab pour ouvrir les fichiers .m (utilisateur Windows courant seulement)."""
    if os.name != "nt":
        raise ValueError("Disponible uniquement sous Windows.")
    import winreg
    if getattr(sys, "frozen", False):
        command = f'"{sys.executable}" "%1"'
    else:
        command = f'"{sys.executable}" "{os.path.abspath(sys.argv[0])}" "%1"'
    icon = os.path.join(UI, "icone.ico")
    root = r"Software\Classes"
    for key, value in ((r"MiniLab.m", "Fichier MiniLab"), (r"MiniLab.m\DefaultIcon", icon),
                       (r"MiniLab.m\shell\open\command", command)):
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, root + "\\" + key) as k:
            winreg.SetValueEx(k, None, 0, winreg.REG_SZ, value)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, root + r"\.m\OpenWithProgids") as k:
        winreg.SetValueEx(k, "MiniLab.m", 0, winreg.REG_SZ, "")


def work_folder(settings):
    """Dossier de travail de départ ; les exemples y sont copiés la première fois."""
    if settings["dossier"] and os.path.isdir(settings["dossier"]):
        return settings["dossier"]
    home = os.path.expanduser("~")
    documents = os.path.join(home, "Documents")
    folder = os.path.join(documents if os.path.isdir(documents) else home, "MiniLab")
    try:
        if not os.path.isdir(folder):
            shutil.copytree(EXAMPLES, folder)
    except OSError:
        return home
    return folder


def make_server(files=(), port=0):
    sys.setrecursionlimit(12000)                 # récursion .m jusqu'à 500 appels
    threading.stack_size(64 * 1024 * 1024)
    session = Session(work_folder(donnees.settings()))
    session.files_to_open = [os.path.abspath(f) for f in files if f.lower().endswith(".m")]
    if session.files_to_open:
        session.it.cwd = os.path.dirname(session.files_to_open[0])
    # arrêt automatique quand la fenêtre est fermée (il n'y a pas de console)
    activity = {"last": time.monotonic(), "seen": False, "bye": False}
    token = secrets.token_urlsafe(24)
    static = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
              "/style.css": ("style.css", "text/css"), "/icone.png": ("icone.png", "image/png"),
              "/favicon.ico": ("icone.ico", "image/x-icon")}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, status, body, kind="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", kind if kind.startswith("image/") else kind + "; charset=utf-8")
            # l'interface ne peut contacter que MiniLab lui-même
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; "
                             "style-src 'self' 'unsafe-inline'")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def handle_one_request(self):
            try:
                super().handle_one_request()
            except ConnectionError:                     # fenêtre fermée pendant l'envoi
                self.close_connection = True

        def local_host(self):
            return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

        def do_GET(self):
            path = urlparse(self.path).path
            if not self.local_host() or path not in static:
                return self.send(404, b"{}")
            name, kind = static[path]
            with open(os.path.join(UI, name), "rb") as f:
                self.send(200, f.read(), kind)

        def do_POST(self):
            # le jeton empêche toute autre page web de piloter l'interpréteur
            if not self.local_host() or not secrets.compare_digest(
                    self.headers.get("X-Jeton", "").encode(), token.encode()):
                return self.send(403, b"{}")
            try:
                length = int(self.headers.get("Content-Length", 0))
                if length > 30_000_000:
                    raise ValueError("Requête trop volumineuse.")
                data = json.loads(self.rfile.read(length) or b"{}")
                name = urlparse(self.path).path.removeprefix("/api/")
                activity.update(last=time.monotonic(), seen=True, bye=name == "bye")
                result = {"ok": True} if name == "bye" else session.api(name, data)
            except Exception as e:
                result = {"error": str(e)}
            self.send(200, json.dumps(result).encode())

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.daemon_threads = True
    url = f"http://127.0.0.1:{server.server_port}/#{token}"

    def watch():
        silent = 0
        while True:
            time.sleep(2)
            idle = time.monotonic() - activity["last"]
            limit = 6 if activity["bye"] else 90 if activity["seen"] else 180
            silent = silent + 1 if idle > limit else 0
            if silent >= 3:                      # trois contrôles : tolère la mise en veille du PC
                session.it.stop = True
                server.shutdown()
                return

    threading.Thread(target=watch, daemon=True).start()
    return server, url
