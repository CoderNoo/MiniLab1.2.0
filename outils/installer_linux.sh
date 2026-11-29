#!/bin/sh
# Installe MiniLab pour l'utilisateur courant (sans « sudo »).
set -e
ICI=$(cd "$(dirname "$0")" && pwd)
APP="$HOME/.local/share/minilab-app"
MENU="$HOME/.local/share/applications"
ICONES="$HOME/.local/share/icons/hicolor/256x256/apps"
if [ "$(id -u)" = 0 ] && [ -n "$SUDO_USER" ]; then echo "Lancez ce script sans sudo."; exit 1; fi
[ -x "$ICI/app/MiniLab" ] || { echo "Décompressez toute l'archive avant d'installer."; exit 1; }
rm -rf "$APP"
mkdir -p "$APP" "$MENU" "$ICONES" "$HOME/.local/bin"
cp -a "$ICI/app/." "$APP/"
cp "$ICI/desinstaller.sh" "$APP/"
cp "$ICI/minilab.png" "$ICONES/minilab.png"
ln -sf "$APP/MiniLab" "$HOME/.local/bin/minilab"
cat > "$MENU/minilab.desktop" <<FIN
[Desktop Entry]
Type=Application
Name=MiniLab
Comment=Écrire et exécuter des fichiers .m
Exec="$APP/MiniLab" %F
Icon=minilab
Terminal=false
Categories=Education;Science;Math;
MimeType=text/x-matlab;
FIN
update-desktop-database "$MENU" 2>/dev/null || true
echo "MiniLab est installé : ouvrez-le depuis le menu des applications."
echo "Désinstallation : sh ~/.local/share/minilab-app/desinstaller.sh"
