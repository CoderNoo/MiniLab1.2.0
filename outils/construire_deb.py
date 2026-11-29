"""Fabrique le paquet Linux dist/minilab_<version>_amd64.deb après « python outils/construire.py »."""
import os
import shutil
import subprocess
import tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD, DIST = os.path.join(ROOT, "build"), os.path.join(ROOT, "dist")
PACKAGE = os.path.join(BUILD, "deb")


def write(path, text, mode=0o644):
    full = os.path.join(PACKAGE, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.chmod(full, mode)


def main():
    with open(os.path.join(BUILD, "version.txt")) as f:
        version = f.read().strip()
    shutil.rmtree(PACKAGE, ignore_errors=True)
    shutil.copytree(os.path.join(DIST, "MiniLab"), os.path.join(PACKAGE, "opt", "minilab"), symlinks=True)
    os.makedirs(os.path.join(PACKAGE, "usr", "bin"))
    os.symlink("/opt/minilab/MiniLab", os.path.join(PACKAGE, "usr", "bin", "minilab"))
    icons = os.path.join(PACKAGE, "usr", "share", "icons", "hicolor", "256x256", "apps")
    os.makedirs(icons)
    shutil.copy(os.path.join(BUILD, "app", "ui", "icone.png"), os.path.join(icons, "minilab.png"))
    write("usr/share/applications/minilab.desktop", """[Desktop Entry]
Type=Application
Name=MiniLab
Comment=Écrire et exécuter des fichiers .m
Exec=/usr/bin/minilab %F
Icon=minilab
Terminal=false
Categories=Education;Science;Math;
MimeType=text/x-matlab;
""")
    size = sum(os.path.getsize(os.path.join(d, n)) for d, _, names in os.walk(PACKAGE) for n in names
               if not os.path.islink(os.path.join(d, n))) // 1024
    write("DEBIAN/control", f"""Package: minilab
Version: {version}
Section: science
Priority: optional
Architecture: amd64
Maintainer: CoderNoo <noreply@github.com>
Installed-Size: {size}
Depends: libc6 (>= 2.35)
Recommends: xdg-utils
Suggests: chromium
Homepage: https://github.com/CoderNoo/MiniLab1.2.0
Description: MiniLab, petit environnement pour les fichiers .m
 Éditeur, console, variables, graphiques et erreurs expliquées.
 Fonctionne hors ligne ; les mises à jour se font depuis MiniLab.
""")
    for folder, _, _ in os.walk(PACKAGE):
        os.chmod(folder, 0o755)
    target = os.path.join(DIST, f"minilab_{version}_amd64.deb")
    subprocess.check_call(["dpkg-deb", "--root-owner-group", "--build", PACKAGE, target])
    print(target)
    universal(version)


def universal(version):
    """Archive pour les autres distributions, avec son script d'installation."""
    folder = os.path.join(BUILD, "tar", f"MiniLab-{version}")
    shutil.rmtree(os.path.dirname(folder), ignore_errors=True)
    shutil.copytree(os.path.join(DIST, "MiniLab"), os.path.join(folder, "app"), symlinks=True)
    for source, name in (("installer_linux.sh", "installer.sh"), ("desinstaller_linux.sh", "desinstaller.sh")):
        shutil.copy(os.path.join(ROOT, "outils", source), os.path.join(folder, name))
        os.chmod(os.path.join(folder, name), 0o755)
    shutil.copy(os.path.join(BUILD, "app", "ui", "icone.png"), os.path.join(folder, "minilab.png"))
    target = os.path.join(DIST, f"MiniLab-{version}-linux-x86_64.tar.gz")
    with tarfile.open(target, "w:gz") as archive:
        archive.add(folder, arcname=os.path.basename(folder))
    print(target)


if __name__ == "__main__":
    main()
