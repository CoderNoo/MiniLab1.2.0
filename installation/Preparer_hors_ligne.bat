@echo off
cd /d "%~dp0.."
set PY=py
where py >nul 2>nul || set PY=python
%PY% --version >nul 2>nul || (echo Python 3 est introuvable. Installez-le depuis https://www.python.org en cochant "Add python.exe to PATH". & pause & exit /b 1)
%PY% -m pip download -r requirements.txt -d paquets
if errorlevel 1 (echo Echec du telechargement.) else (echo Copiez tout ce dossier sur une cle USB puis lancez installation\Installer.bat sur l'autre PC.)
pause
