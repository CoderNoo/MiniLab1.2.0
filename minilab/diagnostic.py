"""Diagnostic intégré : vérifie en lecture seule l'état de l'installation et des données de MiniLab.
Rien n'est envoyé nulle part ; le rapport peut être copié à la main si l'on veut de l'aide."""
import json
import os
import shutil
import sys
import tempfile

from . import donnees

OK, WARN, BAD = "ok", "warn", "bad"


def short(path):
    home = os.path.expanduser("~")
    return str(path).replace(home, "~") if home and home != "~" else str(path)


def folder_size(path):
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


def human(n):
    for unit in ("o", "Ko", "Mo", "Go"):
        if n < 1024 or unit == "Go":
            return f"{n:.0f} {unit}" if unit == "o" else f"{n:.1f} {unit}"
        n /= 1024


def row(level, fr, en, detail=""):
    return {"level": level, "label": [fr, en], "detail": detail}


def json_state(name, limit, t):
    path = os.path.join(donnees.folder(), name)
    if not os.path.exists(path):
        return OK, t("absent (sera créé au besoin)", "absent (created when needed)")
    try:
        size = os.path.getsize(path)
        with open(path, encoding="utf-8") as f:
            json.load(f)
    except (OSError, ValueError) as e:
        return BAD, t(f"illisible ({e.__class__.__name__}) : MiniLab l'ignore et repart de zéro", f"unreadable ({e.__class__.__name__}): MiniLab ignores it and starts afresh")
    return (WARN if size > limit else OK), human(size)


def run(program_folder, version, settings=None, lang="fr"):
    def t(fr, en):
        return en if lang == "en" else fr
    out = []
    data = donnees.folder()
    out.append(row(OK, "Version de MiniLab", "MiniLab version", f"{version} — Python {sys.version.split()[0]}"))
    # dossier de données : écriture possible et place restante
    try:
        probe = tempfile.NamedTemporaryFile(dir=data, prefix="diag", delete=True)
        probe.write(b"ok")
        probe.close()
        free = shutil.disk_usage(data).free
        level = BAD if free < 10_000_000 else WARN if free < 100_000_000 else OK
        out.append(row(level, "Dossier de données", "Data folder", t(f"{short(data)} — {human(free)} libres", f"{short(data)} — {human(free)} free")))
    except OSError as e:
        out.append(row(BAD, "Dossier de données", "Data folder", t(f"{short(data)} — écriture impossible ({e.strerror}) : les réglages ne seront pas enregistrés", f"{short(data)} — cannot write ({e.strerror}): settings will not be saved")))
    for name, fr, en, limit in (("reglages.json", "Paramètres", "Settings", 100_000), ("seance.json", "Séance précédente", "Previous session", 5_000_000),
                                ("fenetre.json", "Taille de la fenêtre", "Window size", 10_000)):
        level, detail = json_state(name, limit, t)
        out.append(row(level, fr, en, detail))
    for sub, fr, en in (("versions", "Anciennes versions", "Older versions"), ("corbeille", "Corbeille de MiniLab", "MiniLab trash"),
                        ("navigateur", "Profil de la fenêtre", "Window profile")):
        path = os.path.join(data, sub)
        size = folder_size(path) if os.path.isdir(path) else 0
        out.append(row(WARN if size > 500_000_000 else OK, fr, en, human(size)))
    # bibliothèques de calcul
    for module, fr, en in (("numpy", "Calcul (numpy)", "Computation (numpy)"), ("scipy", "Calcul avancé (scipy)", "Advanced computation (scipy)"),
                           ("matplotlib", "Graphiques (matplotlib)", "Plots (matplotlib)")):
        try:
            mod = __import__(module)
            out.append(row(OK, fr, en, getattr(mod, "__version__", "")))
        except Exception as e:
            out.append(row(BAD, fr, en, t(f"indisponible ({e.__class__.__name__})", f"unavailable ({e.__class__.__name__})")))
    # dossier de travail
    work = (settings or {}).get("dossier") or os.path.join(os.path.expanduser("~"), "MiniLab")
    if os.path.isdir(work) and os.access(work, os.W_OK):
        out.append(row(OK, "Dossier de travail", "Working folder", short(work)))
    elif os.path.isdir(work):
        out.append(row(WARN, "Dossier de travail", "Working folder", t(f"{short(work)} — en lecture seule", f"{short(work)} — read-only")))
    else:
        out.append(row(WARN, "Dossier de travail", "Working folder", t(f"{short(work)} — introuvable (MiniLab en choisira un autre)", f"{short(work)} — not found (MiniLab will pick another)")))
    # petit calcul de contrôle, tracé compris
    try:
        from .interpreteur import Interpreter
        text = []
        it = Interpreter(write=text.append, read=lambda p: "n")
        it.cwd = tempfile.gettempdir()
        it.run("disp(sum(1:10)); x = linspace(0, 1, 5); plot(x, x.^2); disp(numel(x))")
        it.figures.render()
        it.figures.close("all")
        good = "".join(text).split() == ["55", "5"]
        out.append(row(OK if good else BAD, "Calcul et tracé d'essai", "Test calculation and plot", t("réussi", "passed") if good else t("résultat inattendu", "unexpected result")))
    except Exception as e:
        out.append(row(BAD, "Calcul et tracé d'essai", "Test calculation and plot", t(f"échec : {getattr(e, 'message', e)}", f"failed: {getattr(e, 'message', e)}")))
    # intégrité des fichiers du programme
    try:
        from . import integrite
        r = integrite.verify(program_folder)
        if not r.get("available"):
            out.append(row(WARN, "Fichiers du programme", "Program files", t("pas de liste d'empreintes dans cette copie", "no fingerprint list in this copy")))
        else:
            level = OK if not r["damaged"] and not r["missing"] else BAD
            out.append(row(level, "Fichiers du programme", "Program files", t(f"{r['ok']} sur {r['listed']} conformes", f"{r['ok']} of {r['listed']} match") + (t(" — réinstallez MiniLab (vos données sont conservées)", " — reinstall MiniLab (your data is kept)") if level == BAD else "")))
    except Exception as e:
        out.append(row(WARN, "Fichiers du programme", "Program files", t(f"contrôle impossible ({e.__class__.__name__})", f"check impossible ({e.__class__.__name__})")))
    if os.environ.get("MINILAB_SANS_FENETRE") != "1" and "--securise" in sys.argv:
        out.append(row(WARN, "Mode sans échec", "Safe mode", t("actif : vos réglages ne sont pas utilisés dans cette fenêtre", "on: your settings are not used in this window")))
    return out


def as_text(rows, lang="fr"):
    mark = {OK: "[ok]", WARN: "[à voir]", BAD: "[problème]"}
    i = 1 if lang == "en" else 0
    return "\n".join(f"{mark[r['level']]} {r['label'][i]} : {r['detail']}" for r in rows)
