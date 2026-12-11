"""Installe MiniLab pour l'utilisateur Windows courant (sans droits administrateur)."""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.dirname(HERE)                      # le dossier de MiniLab
PACKAGES = os.path.join(SOURCE, "paquets")          # présent = installation sans Internet


def main():
    if os.name != "nt":
        sys.exit("Cet installateur est prévu pour Windows. Ailleurs : python3 minilab.py")
    target = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "MiniLab")
    if os.path.normcase(SOURCE) == os.path.normcase(target):
        sys.exit("Lancez l'installateur depuis le dossier décompressé.")
    print("Installation dans", target)
    os.makedirs(target, exist_ok=True)
    for name in ("minilab", "ui", "exemples"):
        shutil.rmtree(os.path.join(target, name), ignore_errors=True)
        shutil.copytree(os.path.join(SOURCE, name), os.path.join(target, name),
                        ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("minilab.py", "version.json", "requirements.txt", "LISEZMOI.txt", "LICENCE.txt", "THIRD_PARTY_NOTICES.md"):
        if os.path.isfile(os.path.join(SOURCE, name)):        # les mentions légales suivent le logiciel installé
            shutil.copy2(os.path.join(SOURCE, name), target)
    shutil.copy2(os.path.join(HERE, "Desinstaller.bat"), target)

    venv = os.path.join(target, "env")
    python = os.path.join(venv, "Scripts", "python.exe")
    if not os.path.isfile(python):
        print("Préparation de l'environnement…")
        subprocess.check_call([sys.executable, "-m", "venv", venv])
    command = [python, "-m", "pip", "install", "--disable-pip-version-check", "-r",
               os.path.join(target, "requirements.txt")]
    if os.path.isdir(PACKAGES):
        command += ["--no-index", "--find-links", PACKAGES]
        print("Installation des bibliothèques depuis le dossier « paquets » (hors ligne)…")
    else:
        print("Téléchargement des bibliothèques (Internet nécessaire cette seule fois)…")
    subprocess.check_call(command)

    def q(text):                                    # chaîne PowerShell entre apostrophes
        return "'" + text.replace("'", "''") + "'"

    pythonw = os.path.join(venv, "Scripts", "pythonw.exe")
    script = "$s = New-Object -ComObject WScript.Shell\n"
    for place in ("Desktop", "Programs"):
        script += (f"$l = $s.CreateShortcut((Join-Path ([Environment]::GetFolderPath('{place}')) 'MiniLab.lnk'))\n"
                   f"$l.TargetPath = {q(pythonw)}\n"
                   f"$l.Arguments = {q(chr(34) + os.path.join(target, 'minilab.py') + chr(34))}\n"
                   f"$l.WorkingDirectory = {q(target)}\n"
                   f"$l.IconLocation = {q(os.path.join(target, 'ui', 'icone.ico'))}\n"
                   "$l.Save()\n")
    subprocess.check_call(["powershell", "-NoProfile", "-NonInteractive", "-Command", script])
    print("\nTerminé ! Lancez MiniLab avec son icône sur le Bureau ou dans le menu Démarrer.")


if __name__ == "__main__":
    main()
