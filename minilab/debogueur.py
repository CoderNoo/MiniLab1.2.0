"""Débogueur : points d'arrêt et exécution pas à pas du fichier en cours.
L'interpréteur appelle before() avant chaque instruction ; le fil d'exécution attend ici pendant une pause."""
import queue

from .valeurs import summary, size_of, class_of


class Debugger:
    def __init__(self, emit, breaks=(), first=False, long="short"):
        self.emit, self.breaks, self.long = emit, set(int(b) for b in breaks), long
        self.mode, self.depth0 = ("step" if first else "run"), 0
        self.commands = queue.Queue()
        self.paused_line = None

    # -- appelé par l'interpréteur
    def before(self, it, line):
        if it.file_depth:                                  # instruction d'un autre fichier : on ne s'y arrête pas
            return
        depth = len(it.scopes)
        stop_here = (line in self.breaks or self.mode == "step"
                     or (self.mode == "over" and depth <= self.depth0)
                     or (self.mode == "out" and depth < self.depth0))
        if not stop_here:
            return
        self.paused_line = line
        self.emit("debug", line=line, stack=[s.fname or "script" for s in it.scopes], vars=self.rows(it.scope.vars),
                  depth=depth)
        while True:
            try:
                cmd = self.commands.get(timeout=0.2)
                break
            except queue.Empty:
                if it.stop:
                    raise KeyboardInterrupt
        self.paused_line = None
        if cmd == "stop":
            it.stop = True
            raise KeyboardInterrupt
        self.mode = {"continue": "run", "step": "step", "over": "over", "out": "out"}.get(cmd, "run")
        self.depth0 = depth

    def rows(self, variables):
        rows = []
        for name, v in sorted(variables.items(), key=lambda kv: kv[0].lower()):
            try:
                s = size_of(v)
                rows.append({"name": name, "value": summary(v, self.long)[:80], "size": f"{s[0]}x{s[1]}", "class": class_of(v)})
            except Exception:
                rows.append({"name": name, "value": "?", "size": "", "class": ""})
        return rows

    def send(self, cmd):
        self.commands.put(cmd)
