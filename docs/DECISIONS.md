# Décisions de conception (à relire avant toute modification)

Ce journal évite qu'une modification future défasse un choix de sécurité ou de compatibilité. Aucune donnée personnelle n'y figure.

## Mises à jour
- Les copies installées interrogent `manifest.json` à la racine de ce dépôt (branche `main`). **Renommer, déplacer ou rendre privé ce dépôt arrête les mises à jour de toutes les copies installées.**
- Les adresses acceptées sont verrouillées (`OFFICIAL` dans `minilab/maj.py`) ; une adresse de repli n'est acceptée que si elle est signée par la clé de secours.
- Ne jamais intégrer de jeton, mot de passe ou identifiant privé dans le code distribué.
- Changer le lanceur `minilab.py` oblige à réinstaller ; le reste du code se met à jour en ligne.
- Une mise à jour défaillante doit laisser MiniLab sur la version qui fonctionne (`minilab/garde.py`).

## Signature
- Algorithme Ed25519, implémenté sans bibliothèque externe (`minilab/signature.py`), pour rester compatible avec les installateurs déjà distribués.
- Deux clés : signature (signe chaque version) et secours (hors ligne, remplace la clé de signature : numéro de remplacement croissant pour empêcher le rejeu).
- Les clés privées ne passent **jamais** par le dépôt, GitHub Actions ni une conversation : elles sont créées et utilisées sur l'ordinateur du responsable avec `outils/signature.html`.
- Perte des deux clés : les copies installées refusent toute mise à jour ; réinstaller depuis le lien officiel (les données de travail sont conservées).
- Les copies antérieures à 1.2.8 ne vérifient pas les signatures.

## Vie privée
- Aucune télémétrie. Les rapports d'erreur sont anonymisés et envoyés uniquement si l'utilisateur le décide.
- Les clés et le dépôt ne doivent contenir ni nom, ni courriel, ni chemin personnel. Les commits utilisent l'adresse anonyme `noreply`.
- `system`, `dos`, `unix`, `getenv` et l'accès réseau depuis les programmes .m sont volontairement absents ; écraser ou supprimer un fichier demande confirmation.

## Compatibilité
- Les fiches de documentation (`minilab/fiches*.py`) sont testées : chaque exemple s'exécute et son résultat affiché est régénéré par `outils/generer_sorties.py`.
- Les installateurs Windows/Linux (PyInstaller) n'incluent pas le module `minilab` : tout module Python nouveau utilisé par le code doit déjà être embarqué (voir `imports_used` dans `outils/construire.py`).
