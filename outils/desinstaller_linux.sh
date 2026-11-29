#!/bin/sh
# Retire MiniLab. Vos fichiers .m et vos réglages (~/.minilab) sont conservés.
rm -f "$HOME/.local/share/applications/minilab.desktop" "$HOME/.local/share/icons/hicolor/256x256/apps/minilab.png" "$HOME/.local/bin/minilab"
rm -rf "$HOME/.local/share/minilab-app"
echo "MiniLab est désinstallé."
