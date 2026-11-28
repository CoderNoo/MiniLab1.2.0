@echo off
cd /d "%~dp0"
set PY=py
where py >nul 2>nul || set PY=python
%PY% --version >nul 2>nul || (echo Python 3 est introuvable. Installez-le depuis https://www.python.org en cochant "Add python.exe to PATH". & pause & exit /b 1)
%PY% -m pip install numpy matplotlib scipy pyinstaller || (pause & exit /b 1)
%PY% -m PyInstaller --noconfirm --windowed --name MiniLab --icon ui\icone.ico ^
 --add-data "minilab;app/minilab" --add-data "ui;app/ui" --add-data "exemples;app/exemples" --add-data "version.json;app" ^
 --collect-all numpy --collect-all matplotlib --collect-all scipy ^
 --hidden-import http.server --hidden-import difflib --hidden-import secrets --hidden-import queue ^
 --hidden-import urllib.request --hidden-import zipfile --hidden-import hashlib --hidden-import string ^
 --hidden-import cmath --hidden-import base64 minilab.py
echo.
echo Resultat : dossier dist\MiniLab, programme MiniLab.exe
pause
