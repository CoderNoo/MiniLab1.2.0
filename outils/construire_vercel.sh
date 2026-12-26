#!/bin/sh
# Fabrique le site sur Vercel (appelé par vercel.json). Aucune dépendance : Python 3.12 ou plus récent suffit.
set -e
PY=$(command -v python3.12 || command -v python3.13 || command -v python3.14 || command -v python3)
"$PY" outils/generer_site.py
"$PY" outils/site_adresse.py "https://${VERCEL_PROJECT_PRODUCTION_URL:?adresse Vercel absente : activer les variables système dans les réglages du projet}"
# seconde voie de mise à jour : les mêmes fichiers signés que sur GitHub, servis aussi par le site
mkdir -p site-pret/mises-a-jour
cp manifest.json site-pret/manifest.json
cp mises-a-jour/*.zip site-pret/mises-a-jour/
