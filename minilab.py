"""Lanceur de MiniLab : choisit la version la plus récente du programme puis la démarre.

Ce fichier reste fixe ; les mises à jour sont placées dans le dossier de données.
"""
import json
import os
import shutil
import subprocess
import sys
import threading
import traceback
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(getattr(sys, "_MEIPASS"), "app") if getattr(sys, "frozen", False) else HERE


def data_folder():
    path = os.environ.get("MINILAB_DATA")
    if not path:
        if os.name == "nt" and os.environ.get("APPDATA"):
            path = os.path.join(os.environ["APPDATA"], "MiniLab")
        else:
            path = os.path.join(os.path.expanduser("~"), ".minilab")
    os.makedirs(path, exist_ok=True)
    return path


def version_of(folder):
    try:
        with open(os.path.join(folder, "version.json"), encoding="utf-8") as f:
            return tuple(int(x) for x in json.load(f)["version"].split("."))
    except (OSError, ValueError, KeyError):
        return ()


def load_program():
    updates = os.path.join(data_folder(), "maj")
    found = [os.path.join(updates, n) for n in os.listdir(updates)] if os.path.isdir(updates) else []
    found = [f for f in found if not f.endswith(".tmp") and version_of(f) > version_of(BASE)]
    for code in sorted(found, key=version_of, reverse=True) + [BASE]:
        sys.path.insert(0, code)
        try:
            from minilab.serveur import make_server
            return make_server
        except Exception:
            traceback.print_exc()                      # mise à jour défectueuse : on l'ignore
            sys.path.remove(code)
            for name in [m for m in sys.modules if m == "minilab" or m.startswith("minilab.")]:
                del sys.modules[name]
    raise RuntimeError("Programme introuvable. Réinstallez MiniLab.")


def open_window(url):
    """Ouvre une fenêtre « application » avec Edge ou Chrome, sinon le navigateur par défaut."""
    candidates = [shutil.which(n) for n in ("msedge", "chrome", "google-chrome", "chromium",
                                          "google-chrome-stable", "chromium-browser", "microsoft-edge", "brave-browser")]
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"),
                 os.environ.get("LOCALAPPDATA")):
        if base:
            candidates += [os.path.join(base, r"Microsoft\Edge\Application\msedge.exe"),
                           os.path.join(base, r"Google\Chrome\Application\chrome.exe")]
    candidates.append("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    for exe in candidates:
        if exe and os.path.isfile(exe):
            try:
                subprocess.Popen([exe, f"--app={url}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return
            except OSError:
                pass
    webbrowser.open(url)


def alert(message):
    if os.name == "nt":
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, message, "MiniLab", 0x10)
    else:
        print(message, flush=True)
        if sys.platform.startswith("linux") and getattr(sys, "frozen", False) and "--sans-fenetre" not in sys.argv:
            for command in (["zenity", "--error", "--text", message], ["notify-send", "MiniLab", message]):
                if shutil.which(command[0]):
                    subprocess.call(command)
                    break


def clean_environment():
    """Exe Linux : le navigateur et les autres programmes ne doivent pas hériter des bibliothèques de MiniLab."""
    if sys.platform.startswith("linux") and getattr(sys, "frozen", False):
        original = os.environ.pop("LD_LIBRARY_PATH_ORIG", None)
        if original is None:
            os.environ.pop("LD_LIBRARY_PATH", None)
        else:
            os.environ["LD_LIBRARY_PATH"] = original
        for path in ("/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt",
                     "/etc/ssl/ca-bundle.pem", "/etc/pki/tls/cacert.pem", "/etc/ssl/cert.pem"):
            if os.path.isfile(path):                    # nécessaire pour les mises à jour en HTTPS
                os.environ.setdefault("SSL_CERT_FILE", path)
                break


def main():
    clean_environment()
    menu = (sys.platform.startswith("linux") and getattr(sys, "frozen", False)      # lancé depuis le menu
            and "--sans-fenetre" not in sys.argv and not sys.stdout.isatty())
    if sys.stderr is None or sys.stdout is None or menu:   # lancé sans console (pythonw / .exe)
        log = open(os.path.join(data_folder(), "journal.txt"), "w", encoding="utf-8")
        sys.stdout = sys.stderr = log
    try:
        make_server = load_program()
        server, url = make_server([a for a in sys.argv[1:] if not a.startswith("--")])
    except Exception as e:
        traceback.print_exc()
        alert(f"MiniLab n'a pas pu démarrer :\n{e}")
        sys.exit(1)
    print("MiniLab : " + url, flush=True)
    if "--sans-fenetre" not in sys.argv and not getattr(server, "alive", False):   # alive : la fenêtre ouverte reçoit le fichier
        threading.Timer(0.2, open_window, (url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
