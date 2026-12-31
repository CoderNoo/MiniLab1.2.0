"""Petit serveur local (127.0.0.1 uniquement) qui relie l'interface à l'interpréteur."""
import base64
import json
import os
import re
import queue
import secrets
import shutil
import string
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

if os.environ.get("MINILAB_EXT_WORKER"):          # processus isolé d'une extension : aucune application, juste son moteur
    from . import extensions as _extensions
    _extensions.worker_main()

from .fiches import CATEGORIES, FUNCTIONS, LANGUAGE_HELP
from .fiches_plus import CATEGORY_NOTES
from .sorties import SORTIES
from . import garde, icone_windows, pdf
from . import base
from .protection import check_write
from . import confiance, donnees, fenetre, maj, rapports, seance
from .conseils import advice, check
from .ciblage import conseil
from .analyse import MError, KEYWORDS, parse
from .interpreteur import Interpreter
from . import exercices, debogueur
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
        self.secondary = False                  # fenêtre supplémentaire (ouverture dans une nouvelle fenêtre)
        self.activity = {"last": time.monotonic()}
        self.answers = queue.Queue()
        self.busy = False
        self.lock = threading.Lock()
        self.output_size = 0
        self.it = Interpreter(write=self.write, read=self.ask)
        self.it.dialog_hook = self.dialog
        self.it.notify_hook = lambda spec: self.emit("notice", **spec)
        self.it.cwd = folder
        self.it.on_clc = lambda: self.emit("clc")
        self.it.on_edit = lambda path: self.emit("edit", path=path)
        self.it.on_doc = lambda name: self.emit("doc", name=name)
        self.variables = []
        self.dropped = 0
        self.settings = donnees.settings()
        self.it.long = self.settings["format"]
        self.it.lang = self.settings["langue_effective"]; self.it.exam = self.settings["examen"]
        maj.GHOST = self.settings["fantome"]
        history = donnees.load("historique.json", None)
        if history is None:                       # reprise de l'historique de la version 1.0
            try:
                with open(os.path.join(os.path.expanduser("~"), ".minilab_historique.json"),
                          encoding="utf-8") as f:
                    history = json.load(f)
            except (OSError, ValueError):
                history = []
        self.timed_out, self.run_id = False, 0
        self.history = [str(x) for x in history][-500:] if isinstance(history, list) else []
        donnees.drop_obsolete()
        if not self.settings["historique"]:
            donnees.forget_history()
        rapports.PREVENIR[:] = [lambda: self.emit("report")]
        self.client = ""                       # fenêtre active (une seule à la fois)
        self.server = self.restart = None
        if self.settings["rouvrir"]:
            last = donnees.load("etat.json", {}).get("folder")
            if last and os.path.isdir(last):
                self.it.cwd = last
            if self.settings["variables"]:
                seance.load_variables(self.it)
                self.snapshot()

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
        return self.wait_answer()

    def dialog(self, spec):
        """Boîte de dialogue d'un script (inputdlg, questdlg…) : la fenêtre répond en texte JSON."""
        self.emit("dialog", **spec)
        return self.wait_answer()

    def wait_answer(self):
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

    def remember_state(self):
        try:
            donnees.save("etat.json", {"folder": self.it.cwd})
            if self.settings["variables"]:
                seance.save_variables(self.it)
            else:
                donnees.remove("variables.json")
        except Exception:
            seance.note(traceback.format_exc())

    def reprendre_onglets(self):
        """Après un redémarrage de mise à jour, les onglets ouverts reviennent même si « rouvrir » est désactivé."""
        session = donnees.load("seance.json", None)
        if isinstance(session, dict):
            donnees.save("seance.json", dict(session, reprise=True))

    def describe(self, e, code, filename):
        """Tout ce qu'il faut pour expliquer une erreur : quoi, pourquoi, où."""
        where = e.file or filename
        text, source = "", code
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
                "advice": "" if getattr(e, "ext", None) else conseil(e.message, code=source, line=e.line, source=text or None, variables=self.it.base.vars,
                                  noms_connus=set(self.it.builtins) | set(self.it.loaded_functions) | set(self.it.local_functions), cwd=self.it.cwd, examen=self.it.exam),
                "fix": e.fix, "calls": calls, "command": None if filename else code, "ext": getattr(e, "ext", None)}

    def snapshot(self):
        rows = []
        for name, v in sorted(self.it.base.vars.items(), key=lambda kv: kv[0].lower()):
            s = size_of(v)
            rows.append({"name": name, "value": summary(v, self.it.long)[:80],
                         "size": f"{s[0]}x{s[1]}", "class": class_of(v)})
        self.variables = rows
        return rows

    def lib_functions(self, libs):
        """Fonctions définies dans les autres onglets de l'éditeur (fichiers qui ne contiennent que des fonctions)."""
        found = {}
        for lib in (libs if isinstance(libs, list) else [])[:30]:
            try:
                code = str(lib.get("content", ""))
                if len(code) > 200_000 or "function" not in code:
                    continue
                body, functions = parse(code)
                if functions and not body:
                    found.update(functions)
            except Exception:
                continue
        return found

    def load_libs(self, libs):
        self.it.loaded_functions.update(self.lib_functions(libs))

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
        self.timed_out = False
        limit = self.settings.get("limite_temps", 0)
        self.run_id += 1
        if limit:                                # filet de sécurité : durée maximale d'un programme (réglable, 0 = aucune)
            def too_long(mine=self.run_id):
                if self.busy and self.run_id == mine:
                    self.timed_out = True
                    self.it.stop = True
            timer = threading.Timer(limit, too_long)
            timer.daemon = True
            timer.start()
        threading.Thread(target=self._work, args=(code, filename), daemon=True).start()
        return True

    def _work(self, code, filename):
        debugging = self.it.debug is not None
        try:
            self.it.run(code, filename)
        except MError as e:
            self.emit("error", **self.describe(e, code, filename))
        except KeyboardInterrupt:
            if self.timed_out:
                self.emit("error", message=f"Temps maximal dépassé ({self.settings.get('limite_temps')} s) : exécution arrêtée. "
                          "Vous pouvez changer cette limite dans les Paramètres.", file=None, line=None)
            else:
                self.emit("error", message="Exécution interrompue par l'utilisateur.", file=None, line=None)
        except RecursionError:
            self.emit("error", message="Appels trop imbriqués : une fonction semble s'appeler sans fin.", file=None, line=None,
                      advice="Ajoutez un cas d'arrêt à la fonction (par exemple if n <= 1, return, end) et vérifiez qu'à chaque appel la valeur se rapproche de ce cas.")
        except MemoryError:
            self.emit("error", message="Mémoire insuffisante pour cette opération.", file=None, line=None,
                      advice="Réduisez la taille des tableaux demandés, ou traitez les données par morceaux dans une boucle.")
        except Exception as e:
            traceback.print_exc()
            seance.note(traceback.format_exc())
            rapports.capturer(e)
            self.emit("error", message=f"Erreur interne de MiniLab (ce n'est pas une faute de votre programme) : {type(e).__name__}: {e}. "
                      "Votre travail est conservé. Vous pouvez continuer ; si cela se reproduit, copiez le rapport d'erreur (Aide).", file=None, line=None,
                      advice="Relancez la ligne seule dans la fenêtre de commande pour savoir si elle est en cause, puis copiez le rapport (Aide) pour le signaler.")
        finally:
            if debugging:
                self.it.debug = None
                self.emit("debug_end")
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
            self.remember_state()
            self.emit("done", variables=variables, folder=self.it.cwd)

    # ------------------------------------------------------------ requêtes
    def api(self, name, d):
        it = self.it
        if name == "ping":
            return {"minilab": True}
        if name == "geometry":                  # taille et position de la fenêtre, pour la prochaine ouverture
            fenetre.remember(d)
            return {"ok": True}
        if name == "openfiles":                 # second clic sur l'icône avec un fichier
            files = [str(f) for f in d["files"]]
            alive = time.monotonic() - self.activity["last"] < 30      # une fenêtre est bien ouverte
            mode = self.settings["ouverture"]
            if mode == "nouvelle" and alive:                 # sans fenêtre ouverte, le fichier s'ouvre simplement
                spawn_window(files)
                return {"ok": True, "alive": True}      # la nouvelle fenêtre s'ouvre toute seule
            if mode == "demander" and alive:
                self.emit("askopen", files=files)
            else:
                self.files_to_open.extend(files)
                self.emit("wake")                 # réveille la fenêtre pour qu'elle ouvre le fichier tout de suite
            return {"ok": True, "alive": alive}
        if name == "newwindow":                 # choisi dans la question « Ouvrir dans… »
            spawn_window([str(f) for f in d.get("files", [])])
            return {"ok": True}
        if name == "session":
            if self.secondary:                  # une fenêtre supplémentaire ne remplace pas la séance principale
                return {"ok": True}
            if not self.settings["historique"] and isinstance(d["session"], dict):
                d["session"]["console"] = []
            donnees.save("seance.json", d["session"])
            return {"ok": True}
        if name == "seen":
            donnees.save("version_vue.json", maj.current())
            return {"ok": True}
        if name in ("report_preview", "report_send"):
            contenu = rapports.message(d.get("text", ""), d.get("technique", True) is True)
            interdit = bool(self.settings["fantome"] or self.settings["examen"])
            if name == "report_preview":
                return {"message": contenu, "blocked": interdit}
            return {"reference": rapports.envoyer_message(contenu, interdit)}
        if name == "report":
            return {"text": seance.report(maj.current(), d.get("window", []))}
        if name == "restart":
            if self.busy:
                raise ValueError("Arrêtez d'abord l'exécution en cours (Ctrl+C).")
            self.remember_state()
            self.reprendre_onglets()
            self.restart()
            return {"ok": True}
        if name == "base_check":
            return base.verifier()
        if name == "base_install":
            if self.busy:
                raise ValueError("Arrêtez d'abord l'exécution en cours (Ctrl+C).")
            chemin = maj.exclusive(base.telecharger)
            self.remember_state()
            self.reprendre_onglets()
            base.lancer(chemin)
            self.quitter()
            return {"ok": True}
        if name == "reset":
            if self.busy:
                raise ValueError("Arrêtez d'abord l'exécution en cours (Ctrl+C).")
            parts = set(d["parts"])
            if "reglages" in parts:
                donnees.remove("reglages.json")
                self.settings = donnees.settings()
                it.long = "short"
                it.lang = self.settings["langue_effective"]; it.exam = self.settings["examen"]
                maj.GHOST = self.settings["fantome"]
                stored = donnees.load("seance.json", None)
                if isinstance(stored, dict):
                    stored.pop("layout", None)
                    stored.pop("split", None)
                    donnees.save("seance.json", stored)
            if "historique" in parts:
                self.history = []
                donnees.save("historique.json", [])
                donnees.forget_history()
            if "seance" in parts:
                for f in ("brouillons.json", "onglets.json", "variables.json", "etat.json"):
                    donnees.remove(f)
                donnees.save("seance.json", {"tabs": [], "console": [], "recent": []})
                it.base.vars.clear()
                it.global_vars.clear()
                it.base.globals.clear()
                it.figures.close("all")
                self.variables = []
                it.cwd = work_folder(self.settings)
            return {"ok": True}
        if name == "init":
            functions = {k: {"usage": u, "doc": doc} for k, (u, doc) in HELP.items()}
            for k, f in FUNCTIONS.items():
                if k in functions:
                    functions[k] = {"usage": "   |   ".join(f["syntax"]), "doc": f["fr"], "en": f["en"],
                                    "syntax": f["syntax"], "example": f["example"], "cat": f["cat"], "see": f["see"],
                                    **{k: f[k] for k in ("inputs", "outputs", "pitfalls", "examples", "guide") if k in f}}
            return {"functions": functions, "keywords": sorted(KEYWORDS), "history": self.history,
                    "variables": self.variables, "folder": it.cwd, "next": self.total(),
                    "busy": self.busy, "settings": self.settings, "version": maj.current(), "failed": garde.failed_newer(),
                    "data": donnees.folder(), "drafts": donnees.load("brouillons.json", []),
                    "tabs": donnees.load("onglets.json", {}), "windows": os.name == "nt",
                    "files": list(self.files_to_open), "places": places(),
                    "secondary": self.secondary,
                    "session": None if self.secondary else donnees.load("seance.json", None), "news": seance.news(maj.current()),
                    "changes": seance.changes(), "categories": CATEGORIES,
                    "operators": LANGUAGE_HELP, "results": SORTIES, "notes": CATEGORY_NOTES}
        if name == "events":
            return self.since(int(d.get("since", 0)))
        if name == "debug_run":
            self.load_libs(d.get("libs"))
            self.it.debug = debogueur.Debugger(self.emit, d.get("breaks", []), bool(d.get("first")), self.it.long)
            started = self.run(d["code"], d.get("file"), False)
            if not started:
                self.it.debug = None
            return {"ok": started}
        if name == "debug_cmd":
            if self.it.debug is not None:
                self.it.debug.send(str(d.get("cmd", "continue")))
            return {"ok": True}
        if name == "debug_breaks":
            if self.it.debug is not None:
                self.it.debug.breaks = set(int(b) for b in d.get("breaks", []))
            return {"ok": True}
        if name == "exlist":
            done = donnees.load("exercices.json", {}).get("done", [])
            return {"exercises": exercices.listing(done if isinstance(done, list) else [])}
        if name == "excheck":
            result = exercices.check(str(d["id"]), str(d["code"])[:50_000])
            if result["ok"]:
                done = donnees.load("exercices.json", {}).get("done", [])
                if d["id"] not in done:
                    donnees.save("exercices.json", {"done": done + [d["id"]]})
            return result
        if name == "exexpected":
            return exercices.expected(str(d["id"]))
        if name == "exreset":                   # recommencer : efface seulement la progression des exercices
            donnees.save("exercices.json", {"done": []})
            return {"ok": True}
        if name == "exheader":
            return {"header": exercices.header(exercices.BY_ID[str(d["id"])], d.get("lang", "fr"))}
        if name == "dataprev":
            return data_preview(self.it, str(d["path"]))
        if name == "vartable":
            return var_table(self.it, str(d["name"]))
        if name == "run":
            self.load_libs(d.get("libs"))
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
            ext = d.get("ext")
            exts = tuple(x.strip().lower() for x in str(ext).split(",") if x.strip().startswith(".")) if ext else (".m",)
            try:
                with os.scandir(folder) as entries:
                    for e in entries:
                        if e.name.startswith((".", "$")):
                            continue
                        try:
                            if e.is_dir():
                                dirs.append(e.name)
                            elif e.name.lower().endswith(exts):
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
        if name == "jserror":
            rapports.capturer_fenetre(d.get("genre", ""), d.get("fichier", ""), d.get("ligne", 0))
            return {"ok": True}
        if name == "reports":                   # rapports de panne : ce qui est gardé, et ce qui serait envoyé
            interdit = bool(self.settings["fantome"] or self.it.exam)
            action = d.get("action")
            if action == "delete":
                rapports.effacer()
            elif action == "refuse":
                rapports.marquer([r["rapport"]["empreinte"] for r in rapports.en_attente()], "refuse")
            sent = 0
            if action == "send" or (action == "auto" and self.settings["rapports"] == "toujours"):
                sent = rapports.envoyer(interdit)
            return {"reports": rapports.apercu(), "mode": self.settings["rapports"], "blocked": interdit,
                    "pending": len(rapports.en_attente()), "sent": sent, "address": rapports.adresse()}
        if name == "mkdir":
            path = self.path(d["name"], d["folder"])
            os.makedirs(path, exist_ok=False)
            return {"path": path}
        if name == "figexport":                 # enregistrer une figure en PNG, SVG ou PDF
            n, fmt = int(d["number"]), str(d.get("format", "png")).lower()
            fig = self.it.figures.figs.get(n)
            if fig is None:
                raise ValueError("Cette figure n'existe plus.")
            if fmt not in ("png", "svg", "pdf"):
                raise ValueError("Format inconnu : choisissez PNG, SVG ou PDF.")
            import io
            buf = io.BytesIO()
            pdf.enregistrer(fig, buf, fmt, max(50, min(600, int(d.get("dpi", 200)))))
            return {"data": base64.b64encode(buf.getvalue()).decode(), "mime": {"png": "image/png", "svg": "image/svg+xml", "pdf": "application/pdf"}[fmt]}
        if name == "figclose":
            self.it.figures.close(int(d["number"]))
            self.emit("figures", open=sorted(self.it.figures.figs))
            return {"ok": True}
        if name == "fsop":                      # clic droit dans la liste des fichiers
            return file_operation(self.path(d["path"]), str(d["op"]), str(d.get("name", "")))
        if name == "chdir":
            folder = self.path(d["folder"])
            if not os.path.isdir(folder):
                raise ValueError(f"Dossier introuvable : {folder}")
            it.cwd = folder
            donnees.save("etat.json", {"folder": folder})
            return {"folder": folder}
        if name == "open":
            path = self.path(d["path"])
            if not path.lower().endswith(".m"):
                raise ValueError("MiniLab ouvre uniquement les fichiers .m")
            if os.path.getsize(path) > 2_000_000:
                raise ValueError("Fichier trop volumineux (plus de 2 Mo).")
            return {"path": path, "content": read_text(path)}
        if name == "doc_pdf":
            titre = re.sub(r'[^\w .\-]+', " ", str(d.get("title", ""))).strip()[:60] or "Documentation"
            chemin = os.path.join(it.cwd, f"MiniLab - {titre}.pdf")
            check_write(chemin)
            blocs = [(str(s), str(t)) for s, t in d.get("blocks", [])][:4000]
            pdf.ecrire(chemin, blocs)
            return {"path": chemin}
        if name == "save":
            path = self.path(d["path"])
            if not path.lower().endswith(".m"):
                raise ValueError("Seuls les fichiers .m peuvent être enregistrés.")
            if d.get("new") and os.path.exists(path):
                return {"exists": True}
            expect = d.get("expect")
            if expect is not None and os.path.isfile(path) and \
                    read_text(path).replace("\r\n", "\n") not in (expect.replace("\r\n", "\n"), d["content"]):
                return {"changed": True}
            if not os.path.isdir(os.path.dirname(path)):
                raise ValueError(f"Le dossier n'existe pas : {os.path.dirname(path)}")
            # ce que vous écrivez dans MiniLab est de confiance ; un fichier venu d'ailleurs le reste tant que vous ne l'avez pas autorisé
            if not os.path.isfile(path) or confiance.autorise(read_text(path)):
                confiance.autoriser(d["content"])
            donnees.keep_version(path)
            # écriture en deux temps : une coupure de courant ne détruit pas l'ancien fichier
            with open(path + ".tmp", "w", encoding="utf-8", newline="") as f:
                f.write(d["content"])
            os.replace(path + ".tmp", path)
            return {"path": path}
        if name == "versions":
            return {"versions": donnees.list_versions(self.path(d["path"]))}
        if name == "version_read":
            try:
                return {"content": donnees.read_version(self.path(d["path"]), str(d["id"]))}
            except OSError:
                raise ValueError("Cette version n'existe plus.")
        if name == "check":
            return {"problems": check(it, str(d["code"]), d.get("path"), self.lib_functions(d.get("libs")))}
        if name == "tabs":
            donnees.save("onglets.json", {"open": d["open"], "recent": d["recent"]})
            return {"ok": True}
        if name == "associate":
            return {"ok": True, "default": associate()}
        if name == "defaultapps":
            if os.name == "nt":
                os.startfile("ms-settings:defaultapps")
            return {"ok": True}
        if name == "drafts":
            donnees.save("brouillons.json", d["drafts"])
            return {"ok": True}
        if name == "settings":
            self.settings = donnees.settings(d["settings"])
            it.long = self.settings["format"]
            it.lang = self.settings["langue_effective"]; it.exam = self.settings["examen"]
            maj.GHOST = self.settings["fantome"]
            if not self.settings["historique"]:
                donnees.remove("historique.json")
                donnees.forget_history()
            if not self.settings["variables"]:
                donnees.remove("variables.json")
            return {"settings": self.settings}
        if name == "update_check":
            if not self.settings["maj_url"]:
                raise ValueError("Aucune adresse de mise à jour.")
            return maj.check(self.settings["maj_url"])
        if name == "update_online":
            return {"version": maj.exclusive(maj.install_online, self.settings["maj_url"])}
        if name == "update_file":
            return {"version": maj.exclusive(maj.install, base64.b64decode(d["data"]))}
        if name == "ready":                     # la fenêtre fonctionne : version confirmée
            garde.confirm()
            threading.Thread(target=icone_windows.apply, daemon=True).start()
            return {"ok": True}
        if name == "diagnostic":
            from . import diagnostic
            rows = diagnostic.run(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), maj.current(), self.settings,
                                  self.settings["langue_effective"])
            return {"rows": rows, "text": diagnostic.as_text(rows, self.settings["langue_effective"])}
        if name == "ext_list":
            from . import extensions
            return {"rows": extensions.liste(), "journal": extensions.lire_journal()[-30:], "ghost": maj.GHOST, "examen": self.settings["examen"]}
        if name in ("ext_install", "ext_install_file"):
            from . import extensions
            if self.settings["examen"]:
                raise ValueError("Mode examen : les extensions sont désactivées.")
            if name == "ext_install":
                if not self.settings["maj_url"]:
                    raise ValueError("Aucune adresse de mise à jour.")
                return {"id": extensions.exclusive(extensions.installer_en_ligne, str(d.get("id", "")), self.settings["maj_url"])}
            return {"id": extensions.exclusive(extensions.installer_fichier_signe, base64.b64decode(d["data"]), base64.b64decode(d["desc"]))}
        if name == "ext_progress":
            from . import extensions
            return dict(extensions.PROGRESS)
        if name == "ext_toggle":
            from . import extensions
            extensions.regler(str(d.get("id", "")), bool(d.get("actif")))
            return {"ok": True}
        if name == "ext_remove":
            from . import extensions
            extensions.supprimer(str(d.get("id", "")))
            return {"ok": True}
        if name == "update_progress":
            return dict(maj.PROGRESS)
        if name == "integrity":
            from . import integrite
            return integrite.verify(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        if name == "update_restore":
            maj.restore()
            return {"ok": True}
        if name == "variable":
            v = it.base.vars.get(d["name"])
            return {"text": "" if v is None else display(v, d["name"], it.long, it.compact)}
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


def file_operation(path, op, new_name=""):
    """Renommer, créer ou mettre à la corbeille de MiniLab (jamais de suppression définitive : le fichier peut être récupéré)."""
    bad = set('\\/:*?"<>|')
    if op in ("rename", "newfile") and (not new_name or any(c in bad for c in new_name) or new_name in (".", "..") or len(new_name) > 120):
        raise ValueError("Nom invalide : évitez / \\ : * ? \" < > |")
    if op == "rename":
        if not os.path.exists(path):
            raise ValueError("Élément introuvable.")
        target = os.path.join(os.path.dirname(path), new_name)
        if os.path.exists(target):
            raise ValueError(f"« {new_name} » existe déjà.")
        os.rename(path, target)
        return {"path": target}
    if op == "newfile":                         # path = dossier
        if not new_name.lower().endswith(".m"):
            new_name += ".m"
        target = os.path.join(path, new_name)
        if os.path.exists(target):
            raise ValueError(f"« {new_name} » existe déjà.")
        with open(target, "x", encoding="utf-8"):
            pass
        return {"path": target}
    if op == "trash":
        if not os.path.exists(path):
            raise ValueError("Élément introuvable.")
        trash = os.path.join(donnees.folder(), "corbeille")
        os.makedirs(trash, exist_ok=True)
        target = os.path.join(trash, time.strftime("%Y%m%d-%H%M%S-") + os.path.basename(path))
        shutil.move(path, target)
        old = sorted(os.listdir(trash))[:-50]   # on garde les 50 plus récents
        for name in old:
            full = os.path.join(trash, name)
            shutil.rmtree(full, ignore_errors=True) if os.path.isdir(full) else os.remove(full)
        return {"path": target}
    raise ValueError("Opération inconnue.")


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


def data_preview(it, path):
    """Aperçu d'un fichier de données (CSV, TXT…) avant de l'importer."""
    from .fonctions_ajout import read_rows, _is_number
    from .valeurs import Char
    full = os.path.abspath(os.path.join(it.cwd, os.path.expanduser(path)))
    rows, delimiter = read_rows(it, Char.of(full))
    width = max((len(r) for r in rows), default=0)
    header = len(rows) > 1 and all(not _is_number(c, delimiter) for c in rows[0]) and any(_is_number(c, delimiter) for c in rows[1])
    body = rows[1:] if header else rows
    numeric_only = bool(body) and all(_is_number(c, delimiter) for r in body for c in r)
    return {"path": full, "delimiter": delimiter, "rows": rows[:25], "nrows": len(rows), "ncols": width,
            "header": header, "numeric": numeric_only}


def var_table(it, name):
    """Contenu d'une variable sous forme de grille (200 lignes et 40 colonnes au plus)."""
    import numpy as np
    from .valeurs import Char, Cell, numeric, fmt_scalar
    v = it.base.vars.get(name)
    if v is None:
        raise ValueError(f"La variable « {name} » n'existe pas.")
    from .valeurs import TableObj, table_cell_text
    if isinstance(v, TableObj):
        names = v.names[:40]
        grid = [list(names)] + [[table_cell_text(v.cols[k], i, it.long) for k in names] for i in range(min(v.nrows, 199))]
        return {"rows": grid, "size": [v.nrows, len(v.names)], "editable": False, "class": "table", "header": True}
    if isinstance(v, Cell):
        grid = [[summary(c, it.long)[:30] for c in r] for r in v.a[:200, :40]]
        return {"rows": grid, "size": list(v.a.shape), "editable": False, "class": "cell"}
    if isinstance(v, Char):
        return {"rows": [[x] for x in v.lines()[:200]], "size": list(v.a.shape), "editable": False, "class": "char"}
    a = numeric(v)
    editable = a.ndim == 2 and a.dtype.kind == "f" and a.shape[0] <= 200 and a.shape[1] <= 40
    grid = [[(f"{x:.15g}" if editable else fmt_scalar(x, True)) for x in r] for r in a[:200, :40]]
    return {"rows": grid, "size": list(a.shape), "editable": editable, "class": class_of(v)}


def spawn_window(files):
    """Ouvre une nouvelle fenêtre MiniLab indépendante (autre processus) avec ces fichiers."""
    command = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.abspath(sys.argv[0])]
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    subprocess.Popen(command + ["--nouvelle-fenetre"] + list(files), env=env,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def file_icon():
    """Icône des fichiers .m (différente de celle de l'application)."""
    path = os.path.join(UI, "fichier_m.ico")
    return path if os.path.isfile(path) else os.path.join(UI, "icone.ico")


def associate():
    """Déclare MiniLab pour les fichiers .m (utilisateur Windows courant seulement, sans droits d'administrateur).
    Renvoie True si MiniLab est maintenant le programme par défaut ; sinon Windows demande une confirmation."""
    if os.name != "nt":
        raise ValueError("Disponible uniquement sous Windows.")
    import winreg
    import ctypes
    if getattr(sys, "frozen", False):
        command = f'"{sys.executable}" "%1"'
        exe = os.path.basename(sys.executable)
    else:
        command = f'"{sys.executable}" "{os.path.abspath(sys.argv[0])}" "%1"'
        exe = "MiniLab.exe"
    root = r"Software\Classes"

    def put(key, value, name=None):
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, root + "\\" + key) as k:
            winreg.SetValueEx(k, name, 0, winreg.REG_SZ, value)

    put("MiniLab.m", "Fichier MiniLab (.m)")
    put("MiniLab.m\\DefaultIcon", file_icon() + ",0")
    put("MiniLab.m\\shell\\open", "Ouvrir avec MiniLab")
    put("MiniLab.m\\shell\\open\\command", command)
    put("MiniLab.m\\shell\\opennew", "Ouvrir dans une nouvelle fenêtre MiniLab")        # clic droit sur un fichier .m
    put("MiniLab.m\\shell\\opennew\\command", command.replace(' "%1"', ' --nouvelle-fenetre "%1"'))
    put(".m\\OpenWithProgids", "", "MiniLab.m")
    put("Applications\\" + exe + "\\shell\\open\\command", command)      # apparaît dans « Ouvrir avec »
    put("Applications\\" + exe + "\\SupportedTypes", "", ".m")
    put("Applications\\" + exe, "MiniLab", "FriendlyAppName")
    try:                                                          # .m libre : MiniLab devient le programme par défaut
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, root + r"\.m") as k:
            owner = winreg.QueryValueEx(k, None)[0]
    except OSError:
        owner = ""
    if owner in ("", "MiniLab.m"):
        put(".m", "MiniLab.m")
        put(".m", "text/plain", "Content Type")
    ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)      # l'Explorateur rafraîchit les icônes
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\.m\UserChoice") as k:
            return winreg.QueryValueEx(k, "ProgId")[0] == "MiniLab.m"
    except OSError:
        return owner in ("", "MiniLab.m")                    # pas de choix explicite de l'utilisateur


def refresh_association():
    """Au démarrage : si l'association existe déjà pour cet utilisateur, la remet à jour (nouvelle icône, nouveau chemin)."""
    if os.name != "nt":
        return
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\MiniLab.m\DefaultIcon") as k:
            current = winreg.QueryValueEx(k, None)[0]
        if current != file_icon() + ",0":
            associate()
    except Exception:
        pass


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


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"      # sous Windows, deux serveurs pourraient partager le port


class AlreadyRunning:
    def __init__(self, alive=False):
        self.alive = alive                      # une fenêtre répond déjà : inutile d'en ouvrir une autre

    def serve_forever(self):
        pass


def running_instance(files):
    """(adresse du MiniLab déjà lancé, fenêtre ouverte ?) ou (None, False)."""
    info = donnees.load("instance.json", None)
    try:
        url, token = info["url"], info["url"].split("#")[1]
        base = url.split("#")[0]
        if not base.startswith("http://127.0.0.1:"):
            return None, False
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def call(name, data):
            request = urllib.request.Request(base + "api/" + name, json.dumps(data).encode(), {"X-Jeton": token})
            with opener.open(request, timeout=1.5) as r:
                return json.loads(r.read())

        if call("ping", {}).get("minilab") is not True:
            return None, False
        alive = False
        if files:
            alive = bool(call("openfiles", {"files": files}).get("alive"))
        return url, alive
    except Exception:
        return None, False


def silence_launcher():
    """Les lanceurs installés avant 1.2.9 ouvrent eux-mêmes une fenêtre (profil Edge habituel, taille au hasard) après le démarrage du serveur.
    Notre fenêtre étant déjà demandée, on remplace leur fonction d'ouverture par une fonction vide : la même mise à jour sert toutes les versions."""
    launcher = sys.modules.get("__main__")
    if launcher is not None and callable(getattr(launcher, "open_window", None)) and getattr(launcher, "__file__", "").lower().endswith(("minilab.py", "minilab.exe")):
        launcher.open_window = lambda *a, **k: None


def start_window(url, extra):
    """Ouvre la fenêtre depuis ce module (donc améliorable par mise à jour). False en cas d'échec : le lanceur prend le relais."""
    if os.environ.get("MINILAB_SANS_FENETRE") == "1":       # essais automatiques
        return False
    try:
        threading.Timer(0.2, fenetre.open_window, (url, extra)).start()
        silence_launcher()
        return True
    except Exception:
        seance.note(traceback.format_exc())
        return False


def make_server(files=(), port=0):
    sys.setrecursionlimit(12000)                 # récursion .m jusqu'à 500 appels
    threading.stack_size(64 * 1024 * 1024)
    files = [os.path.abspath(f) for f in files if f.lower().endswith(".m")]
    if "--securise" in sys.argv and not os.environ.get("MINILAB_RESTART"):
        # mode sans échec : données temporaires et vides (ni séance, ni réglages, ni historique) ; vos fichiers ne sont pas touchés
        import tempfile
        os.environ["MINILAB_DATA"] = tempfile.mkdtemp(prefix="minilab_securise_")
    again = os.environ.pop("MINILAB_RESTART", "")
    secondary = "--nouvelle-fenetre" in sys.argv
    if not again and not secondary:
        url, alive = running_instance(files)
        if url:
            if not alive and "--sans-fenetre" not in sys.argv:       # aucune fenêtre ouverte : on en ouvre une (position mémorisée)
                alive = start_window(url, 0)
            return AlreadyRunning(alive), url
    rapports.installer()                          # pannes en arrière-plan, et arrêt brutal de la séance précédente
    session = Session(work_folder(donnees.settings()))
    session.secondary = secondary
    refresh_association()
    session.files_to_open = files
    session.activity = activity_box = {"last": time.monotonic()}
    if files:
        session.it.cwd = os.path.dirname(files[0])
    # arrêt automatique quand la fenêtre est fermée (il n'y a pas de console)
    activity = activity_box
    activity.update(seen=False, bye=False)
    token = secrets.token_urlsafe(24)
    if again:                                    # redémarrage : même adresse, la fenêtre reste ouverte
        port, token = int(again.split(":")[0]), again.split(":")[1]
    static = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
              "/style.css": ("style.css", "text/css"), "/icone.png": ("icone.png", "image/png"), "/accueil.png": ("accueil.png", "image/png"),
              "/anglais.js": ("anglais.js", "text/javascript"), "/icones.js": ("icones.js", "text/javascript"), "/i18n.js": ("i18n.js", "text/javascript"),
              "/docs.js": ("docs.js", "text/javascript"), "/onglets.js": ("onglets.js", "text/javascript"), "/plus.js": ("plus.js", "text/javascript"),
              "/favicon.ico": ("icone.ico", "image/x-icon")}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, status, body, kind="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", kind if kind.startswith("image/") else kind + "; charset=utf-8")
            # l'interface ne peut contacter que MiniLab lui-même
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; "
                             "style-src 'self' 'unsafe-inline'; base-uri 'none'; form-action 'none'; "
                             "frame-ancestors 'none'; object-src 'none'; require-trusted-types-for 'script'; trusted-types minilab")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.send_header("Cross-Origin-Opener-Policy", "same-origin")
            self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()")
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
            # Fetch Metadata : une requête déclenchée par un autre site est refusée d'office
            if self.headers.get("Sec-Fetch-Site", "same-origin") not in ("same-origin", "none"):
                return False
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
                client = self.headers.get("X-Fenetre", "")
                if name == "init":
                    session.client = client
                    session.emit("takeover", client=client)
                if name not in ("ping", "openfiles") and client != session.client:
                    result = {"stale": True}
                else:
                    if name not in ("ping", "openfiles"):
                        activity.update(last=time.monotonic(), seen=True, bye=name == "bye")
                    result = {"ok": True} if name == "bye" else session.api(name, data)
                    if name == "events" and session.files_to_open and not data.get("since") is None:
                        result["files"], session.files_to_open = session.files_to_open, []
                    if name == "init":
                        session.files_to_open = []
            except Exception as e:
                if not isinstance(e, (ValueError, OSError)):
                    seance.note(traceback.format_exc())
                    rapports.capturer(e, "requete")
                result = {"error": str(e)}
            self.send(200, json.dumps(result).encode())

    for attempt in range(50):
        try:
            server = Server(("127.0.0.1", port), Handler)
            break
        except OSError:
            if attempt == 49:
                port = 0
                server = Server(("127.0.0.1", 0), Handler)
            else:
                time.sleep(0.2)
    url = f"http://127.0.0.1:{server.server_port}/#{token}"

    if not secondary:                            # la fenêtre principale reste celle que les doubles-clics trouvent
        donnees.save("instance.json", {"url": url})

    def relaunch():
        time.sleep(0.4)                          # laisser partir la réponse
        server.shutdown()
        server.server_close()
        donnees.remove("instance.json")
        env = dict(os.environ, MINILAB_RESTART=f"{server.server_port}:{token}", PYINSTALLER_RESET_ENVIRONMENT="1")
        command = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.abspath(sys.argv[0])]
        subprocess.Popen(command + ["--sans-fenetre"], env=env)

    session.restart = lambda: threading.Thread(target=relaunch, daemon=False).start()

    def stop_for_installer():
        time.sleep(0.6)                          # laisser partir la réponse
        server.shutdown()
        server.server_close()
        donnees.remove("instance.json")

    session.quitter = lambda: threading.Thread(target=stop_for_installer, daemon=False).start()
    base.inscrire_version()

    def watch():
        silent, previous = 0, time.monotonic()
        while True:
            time.sleep(2)
            now = time.monotonic()
            if now - previous > 10:               # le PC sortait de veille : on repart de zéro
                activity["last"] = now
            previous = now
            # une fenêtre réduite ou mise en sommeil par le navigateur peut se taire longtemps
            limit = 6 if activity["bye"] else 1800 if activity["seen"] else 180
            silent = silent + 1 if now - activity["last"] > limit and not session.busy else 0
            if silent >= 3:
                session.it.stop = True
                if not secondary:
                    donnees.remove("instance.json")
                server.shutdown()
                return

    threading.Thread(target=watch, daemon=True).start()
    if not again and "--sans-fenetre" not in sys.argv:
        server.alive = start_window(url, 1 if secondary else 0)      # True : le lanceur n'ouvre rien lui-même
    return server, url
