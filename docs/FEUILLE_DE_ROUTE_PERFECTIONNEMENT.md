# MiniLab : feuille de route de perfectionnement

Établie le 23 décembre 2026 sur la version 1.3.3 publiée. Elle passe avant les nouvelles fonctions de `FEUILLE_DE_ROUTE.md`.

## Ce qui a été vérifié

- Les 47 tests du projet passent ; la publication 1.3.3 est conforme (empreinte, signature, contenu).
- Essais de saturation : tableaux démesurés, récursion sans fin, format géant sont refusés avec un message clair.
- Interface essayée sous Linux (navigateur Chromium) en 1366×768, 800×600 et 480×700.
- **Non vérifié** : Windows réel, lecteur d'écran, valeurs comparées à un vrai Matlab, installateurs, bouton Arrêter pendant un long calcul interne.

## Constats

| # | Gravité | Constat | Preuve |
|---|---------|---------|--------|
| C1 | Haute | Un script `.m` exécuté peut écrire sans confirmation dans les fichiers de démarrage de la session (`.bashrc`, `autostart`, `.ssh`). Un script reçu d'autrui peut donc installer un programme qui se relance seul. | Essai sous Linux : 3 écritures réussies sur 3. |
| C2 | Haute, à confirmer | Sous Windows, le dossier « Démarrage » de l'utilisateur n'est pas dans les zones protégées. | Lecture de `minilab/protection.py`, non essayé. |
| C3 | Haute | L'extension « symbolique » est proposée mais son téléchargement échoue (404). | Requête sur l'adresse signée. |
| C4 | Moyenne | Le mode restreint pour scripts inconnus, convenu le 13 décembre, est introuvable dans le code. | Recherche dans le code. |
| C5 | Moyenne | Fonctions Matlab absentes (liste plus bas). | 381 noms interrogés. |
| C6 | Moyenne | En 800×600, la fenêtre de figure dépasse l'écran (axe horizontal coupé). | Capture. |
| C7 | Moyenne | En 800×600, les onglets Affichage et Aide ne sont plus visibles. | Capture. |
| C8 | Faible | En 800×600, la notification de version recouvre les boutons de la page d'accueil. | Capture. |
| C9 | Faible | En 480 px de large, la barre du haut déborde de 280 px. | Mesure dans le navigateur. |

## Lots de travail

Chaque lot se termine par : un test qui reproduit le défaut, la correction, les 47 tests et plus, puis votre accord avant toute publication.

### Lot 0 : remettre l'extension en ligne (sans nouvelle version)
- C3. La branche `publier-extension` est prête (archive identique à celle signée). Elle attend votre accord.

### Lot 1, version 1.3.4 : fermer la porte aux scripts malveillants
- C1, C2 : protéger les emplacements de démarrage et les fichiers de configuration de session (Windows et Linux).
- C4 : un script venu d'ailleurs demande confirmation avant d'écrire ou de supprimer hors de son dossier.
- Revue de sécurité du changement (`differential-review`), puis recherche de réglages risqués (`insecure-defaults`).

### Lot 2, version 1.3.5 : les fonctions qui manquent
1. Texte : `join`, `split`, `replace`, `compose`, `pad`, `strings`, `extractBetween`, `insertAfter`, `insertBefore`.
2. Données et statistiques : `detrend`, `mad`, `smoothdata`, `fillmissing`, `isoutlier`, `normrnd`, `randsample`, `clearvars`.
3. Mathématiques : `gammaln`, `beta`, `atan2d`, `pascal`, `hankel`, `ishermitian`, `isbanded`.
4. Plus lourd, à décider ensuite : `datetime`, `categorical`, `xlsread`, `exportgraphics`, `inputdlg`, `uigetfile`, images et son.

Chaque fonction arrive avec sa fiche et son exemple testé. Rédaction originale : rien n'est copié de la documentation MathWorks.

### Lot 3, version 1.3.6 : interface sur petits écrans
- Fait en 1.3.6 : C6, C7, C9 (largeur minimale de 760 px assumée), C8 déjà réglé, ruban repliable, fichier vide, essai de données extrêmes. Reste : revue d'accessibilité complète.
- C6 à C9, puis essais avec données extrêmes (`break-ui`) et revue d'accessibilité (`web-design-guidelines`).

### Lot 4 : chasser les bugs avant vous (à chaque version)
| Risque pas encore testé | Essai à ajouter |
|---|---|
| Arrêt d'un calcul long interne (grande matrice, `integral`, `ode45`) | Lancer puis Arrêter, avec délai maximal |
| Coupure pendant une mise à jour ou disque plein | Simuler, vérifier le retour à la version précédente |
| Chemins avec accents, espaces, apostrophes | Ouvrir, enregistrer, exécuter |
| Fichiers `.m` en encodage Windows | Ouvrir, enregistrer, rouvrir sans perte |
| Affichage différent de Matlab | Exécuter `outils/reference_matlab.m` dans un vrai Matlab et comparer |
| Comportement sous Windows | `docs/LISTE_CONTROLE_WINDOWS.md` sur un vrai PC |

### Ensuite
Reprendre `FEUILLE_DE_ROUTE.md` à partir du Carnet.

## Conformité
- Faire la recherche de marque sur « MiniLab » avant toute communication large.
- Garder la mention de non-affiliation à MathWorks et les licences des bibliothèques à jour à chaque ajout.

## Design futur (noté le 27 décembre 2026)

Règle : on retouche sans déplacer les repères (mêmes onglets, mêmes panneaux, mêmes dessins d'icônes, mêmes couleurs).
Constats tirés de captures en 1280×760, à confirmer sur le PC Windows.

1. 1.3.5, respirer : accueil moins chargé (retirer la carte « Bienvenue » qui répète le bandeau) ; la notification de version ne recouvre plus l'historique.
2. 1.3.6, gagner de la place : ruban repliable (il occupe environ un sixième de la hauteur) ; panneaux vides (espace de travail, historique) plus discrets ; éditeur vide qui propose d'ouvrir un exemple.
3. Ensuite : thème sombre et lisibilité vérifiés écran par écran ; micro-réactions des boutons, sans animation décorative.
