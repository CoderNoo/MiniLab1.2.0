# Sécurité de MiniLab

MiniLab travaille **uniquement sur votre ordinateur**. Il n'envoie aucune donnée : pas de télémétrie, pas de compte, pas de synchronisation.
La seule connexion est la vérification des mises à jour, qui télécharge un fichier de description puis l'archive depuis ce dépôt.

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

## Signaler un problème de sécurité
Ouvrez une « issue » sur ce dépôt en décrivant le problème sans détail personnel. N'y joignez aucun fichier personnel.
