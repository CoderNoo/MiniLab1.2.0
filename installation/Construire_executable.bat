@echo off
cd /d "%~dp0.."
rem Fabrique dist\MiniLab\MiniLab.exe sur ce PC
py -m pip install numpy matplotlib scipy pyinstaller || (pause & exit /b 1)
py outils\construire.py
pause
