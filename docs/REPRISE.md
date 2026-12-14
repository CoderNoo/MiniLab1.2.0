# Guide de reprise : si le responsable est indisponible

À remettre (copie papier ou fichier chiffré) à une personne de confiance. Rien de secret n'est écrit ici.

## Ce qu'il faut pour continuer le projet
1. **Accès au compte GitHub** du projet (authentification à deux facteurs : prévoir la récupération des codes).
2. **Les clés privées** (signature et secours), chiffrées, avec leur mot de passe rangé séparément : voir `docs/GUIDE_CLES_ET_DEPOT.md`.
3. **Le code source** : `git clone` du dépôt (copie locale à jour toutes les semaines sur un disque externe).
4. **Un PC Windows** pour les essais d'installation (`docs/LISTE_CONTROLE_WINDOWS.md`).

## Publier une mise à jour (résumé)
1. Mettre à jour `version.json`, lancer `python3 tests/tout.py`.
2. Générer le manifeste non signé, le faire signer avec `outils/signature.html`, déposer `manifest.json` et le zip (`mises-a-jour/`) sur `main`.
3. Vérifier avec `outils/verifier_publication.py`.
4. Installateurs : pousser sur la branche `construire-installateurs` (Actions GitHub), puis vérifier la release `telechargement`.

## Sauvegardes à faire
- Dépôt GitHub : copie hors ligne mensuelle.
- Clés : voir le guide des clés.
- Données du site : tout est dans `site/` (le site est régénéré par `outils/generer_site.py`).

## Si le dépôt GitHub devient inaccessible
Les copies installées continuent de fonctionner hors ligne. Les mises à jour s'arrêtent seulement. Voir la procédure de déménagement dans le guide des clés (adresse de repli signée par la clé de secours).
