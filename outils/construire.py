"""Fabrique dist/MiniLab/MiniLab.exe (Windows) à partir de la dernière mise à jour publiée.

Usage :  python outils/construire.py      (pip install numpy matplotlib scipy pyinstaller)
"""
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
APP = os.path.join(BUILD, "app")


def prepare_sources():
    shutil.rmtree(APP, ignore_errors=True)
    for name in ("minilab", "ui", "exemples"):
        shutil.copytree(os.path.join(ROOT, name), os.path.join(APP, name),
                        ignore=shutil.ignore_patterns("__pycache__", "*.svg", "*.pyc"))
    shutil.copy2(os.path.join(ROOT, "version.json"), APP)
    manifest = os.path.join(ROOT, "manifest.json")
    if os.path.isfile(manifest):                       # la mise à jour publiée la plus récente
        with open(manifest, encoding="utf-8") as f:
            info = json.load(f)
        archive = os.path.join(ROOT, info["url"])
        with open(archive, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != info["sha256"]:
                sys.exit("L'archive de mise à jour ne correspond pas au manifest.")
        with zipfile.ZipFile(archive) as z:
            z.extractall(APP)
    with open(os.path.join(APP, "version.json"), encoding="utf-8") as f:
        return json.load(f)["version"]


def imports_used():
    """Le programme est chargé comme des données : on déclare ses imports à PyInstaller."""
    found = {"csv", "datetime", "itertools", "functools", "collections", "statistics", "textwrap",
             "numpy", "matplotlib.figure", "matplotlib.backends.backend_agg",
             "matplotlib.backends.backend_pdf", "matplotlib.backends.backend_svg", "compileall",
             "scipy.io", "scipy.integrate", "scipy.optimize", "winreg", "ctypes.wintypes"}
    folder = os.path.join(APP, "minilab")
    for name in os.listdir(folder):
        if not name.endswith(".py"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            for node in ast.walk(ast.parse(f.read())):
                if isinstance(node, ast.Import):
                    found.update(a.name for a in node.names)
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    found.add(node.module)
    return sorted(m for m in found if not m.startswith("minilab"))


def version_file(version):
    numbers = tuple(([int(x) for x in version.split(".")] + [0, 0, 0, 0])[:4])
    path = os.path.join(BUILD, "version_exe.txt")
    entries = {"CompanyName": "CoderNoo", "ProductName": "MiniLab", "FileDescription": "MiniLab",
               "ProductVersion": version, "FileVersion": version, "OriginalFilename": "MiniLab.exe",
               "InternalName": "MiniLab"}
    strings = ", ".join(f"StringStruct({k!r}, {v!r})" for k, v in entries.items())
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"VSVersionInfo(ffi=FixedFileInfo(filevers={numbers}, prodvers={numbers}),\n"
                f" kids=[StringFileInfo([StringTable('040C04B0', [{strings}])]),\n"
                f" VarFileInfo([VarStruct('Translation', [0x040C, 1200])])])\n")
    return path


def main():
    os.makedirs(BUILD, exist_ok=True)
    version = prepare_sources()
    windows = os.name == "nt"
    command = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--name", "MiniLab",
               "--distpath", os.path.join(ROOT, "dist"), "--workpath", os.path.join(BUILD, "pyi"),
               "--specpath", BUILD,
               "--add-data", APP + os.pathsep + "app",
               "--exclude-module", "minilab",       # indispensable pour que les mises à jour s'appliquent
               "--exclude-module", "tkinter",
               "--noupx"]                       # la compression UPX déclenche de fausses alertes d'antivirus
    if windows:
        command += ["--icon", os.path.join(APP, "ui", "icone.ico"), "--version-file", version_file(version)]
    for module in imports_used():
        if windows or module not in ("winreg", "ctypes.wintypes"):
            command += ["--hidden-import", module]
    for package in ("scipy.io", "scipy.integrate", "scipy.optimize"):
        command += ["--collect-submodules", package]
    subprocess.check_call(command + [os.path.join(ROOT, "minilab.py")], cwd=BUILD)
    with open(os.path.join(BUILD, "version.txt"), "w") as f:
        f.write(version)
    print("MiniLab", version, "construit dans dist/MiniLab")


if __name__ == "__main__":
    main()
