# Sécurité de MiniLab

MiniLab travaille **sur votre ordinateur** : pas de télémétrie, pas de compte, pas de synchronisation.
Il se connecte à Internet dans trois cas seulement :
- la vérification des mises à jour (description signée, puis archive) ;
- les extensions facultatives, téléchargées à votre demande ;
- un rapport de panne ou un message à l'auteur, envoyé seulement après que vous avez vu son contenu exact et accepté (voir `CONFIDENTIALITE.md`). Ces envois sont coupés en mode fantôme et en mode examen.

## Mises à jour signées
Depuis la version 1.2.8, une mise à jour en ligne n'est installée que si son `manifest.json` porte une signature **Ed25519** valide.
- La signature porte sur la version, l'adresse de l'archive et son empreinte SHA-256 : modifier l'un d'eux invalide la signature.
- Le programme connaît **deux clés publiques** (`minilab/signature.py`) : la clé de signature, qui signe chaque mise à jour, et la clé de secours, gardée hors ligne, qui sert seulement à remplacer la clé de signature ou à annoncer une adresse de repli.
- Une clé publique ne contient aucune information personnelle.
- Une version plus ancienne que celle installée est toujours refusée.
- Les fichiers acceptés sont limités à une liste précise (`minilab/*.py`, `ui/*`, `version.json`).
- Si une mise à jour démarre mal, MiniLab revient seul à la version qui fonctionnait.

Vérifier vous-même : `python3 outils/verifier_publication.py` contrôle empreinte, contenu et signature avant publication.

## Extensions facultatives
Téléchargées à la demande, signées, analysées et exécutées dans un processus isolé qui coupe toute tentative dangereuse (Internet, fichiers, programmes) avec un message clair : voir `docs/EXTENSIONS.md`.

## Installateurs
Ils sont fabriqués automatiquement par GitHub (dossier `.github/workflows`) à partir de ce code, sans compression UPX. Chaque publication (« Releases ») contient l'empreinte SHA-256 du fichier.
Windows peut afficher « Windows a protégé votre ordinateur » pour tout programme récent non signé par un éditeur payant : cliquez sur « Informations complémentaires » puis « Exécuter quand même ».

## Contrôles automatiques
- Les tests tournent sur GitHub à chaque envoi de code.
- CodeQL relit le code Python et JavaScript à la recherche de failles connues (`.github/workflows/codeql.yml`).
- Dependabot signale les bibliothèques du site et les actions qui ont une version corrigée.

Ces contrôles réduisent le risque sans le supprimer : aucun ne prouve qu'un programme est sûr.

## Limites connues
- Un script `.m` s'exécute avec vos droits. MiniLab demande votre accord avant d'exécuter un script venu d'ailleurs, mais ce n'est pas un bac à sable : n'exécutez que des fichiers dont vous connaissez la source.
- Les installateurs ne portent pas de signature d'éditeur Windows.

## Signaler un problème de sécurité
Ne publiez pas les détails d'une faille. Utilisez Aide → « Signaler un problème » dans MiniLab (le message est privé), ou ouvrez une « issue » qui demande seulement un contact privé. N'y joignez aucun fichier personnel.
