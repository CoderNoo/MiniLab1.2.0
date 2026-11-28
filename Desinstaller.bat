@echo off
echo Desinstallation de MiniLab. Vos fichiers .m et vos reglages sont conserves.
pause
powershell -NoProfile -Command "foreach($p in 'Desktop','Programs'){Remove-Item (Join-Path ([Environment]::GetFolderPath($p)) 'MiniLab.lnk') -ErrorAction SilentlyContinue}"
cd /d "%TEMP%"
rmdir /s /q "%LOCALAPPDATA%\Programs\MiniLab"
