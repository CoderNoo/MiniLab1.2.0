# MiniLab 1.3.0 – feuille de route

Objectif : une version **complète, optimisée et fiable**, qui reste la référence longtemps (1.3.1 au plus pour corriger).
Elle sera livrée en **plusieurs étapes** (1.3.0-A … E), chacune testée et publiée comme une mise à jour normale ; le numéro 1.3.0 est annoncé quand la dernière étape est terminée.
Règle de cohérence : un même vocabulaire, les mêmes icônes, les mêmes boutons et les mêmes boîtes de dialogue partout ; **aucun onglet n'existe s'il n'apporte pas de vrais outils**.

## 1. Le problème Edge (poids et « natif »)

**Constat honnête.** MiniLab affiche son interface dans Edge/Chrome (`--app=`). Le gestionnaire des tâches voit donc plusieurs processus « Microsoft Edge » (≈ 6 à 8, 300 à 600 Mo en tout) en plus de MiniLab. Aujourd'hui MiniLab ne passe **aucune option** à Edge : il charge le profil habituel de l'utilisateur (extensions, synchronisation, mises à jour en tâche de fond). Le mot « léger » du site doit donc être nuancé (corrigé dans le site dès maintenant).

| Étape | Action | Gain attendu | Risque |
|---|---|---|---|
| A. Rapide (1.3.0-A) | Lancer Edge avec un **profil dédié** (`--user-data-dir`), `--disable-extensions`, `--disable-sync`, `--disable-background-networking`, `--disable-component-update`, `--no-first-run`, limite de processus de rendu | Moins de processus et de mémoire, démarrage plus rapide, aucune extension ni pub, fenêtre vraiment à part | Faible |
| B. Natif (1.3.0-B) | Fenêtre **WebView2** intégrée (module `pywebview` ou appel direct par ctypes) : vraie fenêtre MiniLab, sans barre d'adresse ni profil Edge visible, icône et titre à nous, **boîtes Ouvrir/Enregistrer natives**, glisser-déposer qui donne le **chemin réel** du fichier, menu natif | Aspect et comportement d'un vrai logiciel Windows ; Edge n'est plus « ouvert », seul le composant WebView2 (déjà installé sur Windows 11 et la plupart des Windows 10) tourne | Moyen : à tester sur Windows ; repli automatique sur l'étape A si WebView2 manque |
| C. Mesure (1.3.0-B) | Écran « Diagnostic » : mémoire, processus, temps de démarrage, objectifs chiffrés | On mesure au lieu de deviner | Nul |
| D. Plus tard (post-1.3) | Interface réellement native (Qt) : très lourd (fichiers ≈ 100 Mo de plus) et réécriture complète. **Non retenu** : l'étape B donne l'essentiel du « natif » sans ce coût. | – | – |

Objectifs : démarrage < 2 s, mémoire au repos < 250 Mo (A) puis < 200 Mo (B), installateur ≤ taille actuelle.

## 2. Ouverture des fichiers .m (double-clic)

Déjà en 1.2.9 : icône propre, association, `--nouvelle-fenetre`, réglage `ouverture`. À compléter, à vérifier sur Windows :
1. **Une seule instance qui reçoit les fichiers** : le double-clic envoie le fichier à MiniLab déjà ouvert (au lieu de lancer un second programme).
2. Réglage « Quand MiniLab est déjà ouvert » : **même fenêtre (nouvel onglet)** / **nouvelle fenêtre** / **demander** (avec « se souvenir de mon choix »).
3. Si aucune fenêtre n'est ouverte : MiniLab s'ouvre simplement avec le fichier.
4. Touche **Maj + double-clic** = l'autre choix, ponctuellement.
5. Menu clic droit sur un .m : « Ouvrir dans MiniLab », « Ouvrir dans une nouvelle fenêtre MiniLab », « Exécuter avec MiniLab ».
6. Plusieurs fichiers sélectionnés → plusieurs onglets ; fichier déjà ouvert → on revient sur son onglet.
7. Restauration des onglets fermés, ouverture des .mat, .csv, .txt par « Ouvrir avec ».
8. Avec la fenêtre native (B), le glisser-déposer ouvre le **vrai fichier** (et plus une copie sans nom).

## 3. Des onglets qui contiennent de vrais outils

Principe : **chaque onglet = une catégorie de travail**, avec au moins 5 groupes de commandes réellement utiles ; ce qui est trop mince est fusionné.

| Onglet | Groupes et outils prévus |
|---|---|
| **Accueil** | Nouveau / Ouvrir / Récents · Exécuter (tout, section, sélection) · Variables · Aide rapide · Dossiers favoris |
| **Éditeur** | Commenter, indenter, aligner, tout formater · Aller à la ligne / fonction · **Plan du fichier** (fonctions et sections) · Rechercher et remplacer (fichiers, regex) · **Extraits de code** (boucles, fonctions, tracés) · Comparer deux fichiers · Dossier de travail et arborescence |
| **Déboguer** | Points d'arrêt (conditionnels, désactivables) · Pas à pas · **Pile d'appels** · **Variables espionnées** (expressions) · **Profileur** (temps par ligne/fonction) · tic/toc · Voir une variable pendant la pause |
| **Données** | Assistant d'import (CSV/Excel texte/espaces) · Table des variables (tri, filtre, édition) · Statistiques d'un coup d'œil · Nettoyage (NaN, doublons, normalisation) · Export (CSV, .mat, image) · génération du code équivalent |
| **Graphiques** | Galerie de types (plot, barres, histogramme, surface, contour, polaire, boîte…) · Style (couleurs, lignes, marqueurs, axes, légende) · **Figures en onglets** · Export PNG/SVG/PDF · Barre d'outils zoom/mesure |
| **Calcul** | **Assistants qui écrivent le code** : équations (fzero/fsolve), systèmes linéaires, optimisation (fminsearch/fminunc/linprog), intégrales, équations différentielles (ode45), interpolation et ajustement de courbes, polynômes, transformées de Fourier |
| **Apprendre** | Exercices (étendus à ≥ 60, par niveau et thème) · Parcours guidés · Défis chronométrés · Mode examen · Cours courts intégrés avec exemples exécutables |
| **Affichage** | Thèmes (clair, sombre, contraste), taille du texte, disposition des panneaux, mode projection, plein écran |

## 4. Le moteur : plus complet, plus proche de Matlab

- **Fonctions manquantes** (par lots, chaque lot avec fiche, exemple, résultat, traduction) : optimset/optimget/odeset/odeget, fminunc, fsolve, lsqcurvefit, lsqnonneg, linprog, textscan, copyfile/movefile, typecast, nargchk, cla et le reste des fonctions graphiques, chaînes (regexp complets, strsplit/strjoin/…), fichiers.
- **Tableaux à N dimensions** (cat, squeeze, permute, reshape, ndims, opérations par dimension).
- **Types** : entiers (int8…uint64, saturation), single, logical, char/string, **table, datetime, duration, categorical, containers.Map complet**.
- **Programmation** : `classdef` basique, gestion d'erreurs complète (MException, `error` avec identifiants, `try/catch ME`), `inputParser`, `varargin/varargout/nargin/nargout` partout, fonctions anonymes et handles complets, `evalc`, `assert`.
- **Performance** : compilation des boucles simples vers des opérations numpy, cache d'analyse, mesure par le profileur ; objectif : boucles de 10⁶ itérations en quelques secondes.
- **Fidélité de l'affichage** : formats (`format long`, `short g`…), colonnes, nombres complexes, bool, vides – comparés à des sorties de référence.

## 5. Qualité : ne plus « tomber sur des bugs » trop facilement

1. **Corpus de programmes** : ≥ 300 vrais programmes .m (cours, exercices classiques) avec leur sortie attendue, exécutés à chaque modification (tests « de référence »).
2. **Test automatique de chaque onglet et chaque bouton** (navigateur piloté) : plus aucun bouton sans action testée.
3. **Fuzzing** de l'analyseur : textes aléatoires et mutations de programmes valides → jamais de plantage, toujours un message d'erreur clair.
4. **Contrôle de cohérence automatique** : vocabulaire, traductions FR/EN, icônes, fiches de chaque fonction, noms de fichiers autorisés par la mise à jour.
5. **CI sur chaque envoi** : tous les tests sous Linux **et Windows** ; une version n'est signée que si tout est vert.
6. **Auto-diagnostic dans le logiciel** (Aide > Diagnostic) : lance un jeu de tests et produit un rapport anonyme à copier.
7. **Rapport d'erreur** enrichi (version, système, pile) toujours anonyme ; journal local lisible.
8. Liste de contrôle Windows (`docs/LISTE_CONTROLE_WINDOWS.md`) refaite à chaque étape ; retours à me transmettre en bloc.

## 6. Autres idées utiles

Barre d'état (ligne/colonne, dossier, état d'exécution) · barre d'outils rapide personnalisable · palette de commandes (Ctrl+Maj+P) · aide contextuelle sur le mot sous le curseur · sauvegarde automatique et récupération après plantage · onglets de figures · export de la documentation en PDF · mode projection pour les cours · nouvelle icône et système de design unique (1.3.0 final).

## 7. Découpage proposé

| Étape | Contenu | Se publie par mise à jour ? |
|---|---|---|
| **1.3.0-A** | Qualité (corpus, test de chaque onglet, CI Windows) · Edge allégé · double-clic complet (instance unique, choix, Maj) | oui (le lanceur : nouvel installateur) |
| **1.3.0-B** | Fenêtre native WebView2 · Diagnostic · Affichage (thèmes, plan, barre d'état) | oui + installateur |
| **1.3.0-C** | Onglets Éditeur, Déboguer, Données, Graphiques refaits avec leurs vrais outils | oui |
| **1.3.0-D** | Moteur : N-D, types, table/datetime, fonctions manquantes, performance | oui |
| **1.3.0-E** | Calcul (assistants), Apprendre (60 exercices, parcours, examen), design final, documentation PDF | oui → **1.3.0** |

Chaque étape : tests verts → paquet signé par vous → publication → vérification sur une copie neuve.
