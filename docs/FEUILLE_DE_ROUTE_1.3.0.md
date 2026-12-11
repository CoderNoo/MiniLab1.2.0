# MiniLab 1.3.0 – feuille de route

Objectif : une version **complète, optimisée et fiable**, qui reste la référence longtemps (1.3.1 au plus pour corriger).
Elle sera livrée en **plusieurs étapes** (1.3.0-A … E), chacune testée et publiée comme une mise à jour normale ; le numéro 1.3.0 est annoncé quand la dernière étape est terminée.
Règle de cohérence : un même vocabulaire, les mêmes icônes, les mêmes boutons et les mêmes boîtes de dialogue partout ; **aucun onglet n'existe s'il n'apporte pas de vrais outils**.

## 0. Rappel des directives déjà données (à ne pas perdre)

Tout ce qui suit fait partie de 1.3.0, en plus de la feuille de route : **grand changement de style (système de design unique)** · **nouvelle icône** · **onglet Applications** (mini-applications : régression, ajustement, équations différentielles, statistiques…) · **modes projection et examen** · **export de la documentation en PDF** · barre d'état · barre d'outils rapide · plan du fichier · aide contextuelle · figures en onglets · réglages améliorés · tables/datetime/categorical · tableaux N-D · fenêtres et boîtes de dialogue toutes harmonisées (accueil, « Quoi de neuf », mises à jour, démarrage) · mise à jour fiable, vérifiée, avec retour automatique à la version qui marche · aucune donnée envoyée, mode fantôme · installateurs de confiance · « TOUT DOIT ÊTRE COHÉRENT » · résultat **professionnel**.

## 1. La RAM : sortir d'Edge

**Constat.** MiniLab affiche son interface dans Edge/Chrome. Edge démarre plusieurs processus (navigateur, rendu, GPU, réseau, utilitaires) : en général plusieurs centaines de Mo (estimation 400–700 Mo ; à mesurer sur votre PC), sans aucune option de MiniLab pour l'alléger. De plus, tous les appareils n'ont pas le même navigateur.

**Décision proposée : une interface native Qt (PySide6), livrée avec MiniLab.**
- Une application Qt ordinaire consomme environ 80–150 Mo (estimation), **un seul processus**, aucune dépendance à Edge ni à un navigateur : même rendu sur tous les PC Windows et Linux.
- Vrai logiciel : fenêtre, menus, clic droit, boîtes Ouvrir/Enregistrer, glisser-déposer des vrais fichiers, barre des tâches, raccourcis, fermeture et confirmations **de MiniLab** (plus rien venant d'Edge), éditeur de code natif rapide (grands fichiers), graphiques matplotlib intégrés dans la fenêtre.
- On **garde tout le moteur** (interpréteur, fonctions, documentation, exercices, mise à jour signée) ; seule la couche d'affichage est réécrite.
- Coût : installateur plus gros (≈ +60 à 90 Mo une fois les modules Qt inutiles retirés) mais **moins de mémoire en fonctionnement**. Interface à réécrire entièrement (c'est le gros du travail de 1.3.0).

**Contrainte importante : les mises à jour par .zip ne peuvent pas apporter Qt** (liste blanche : seulement des .py et fichiers d'interface). Donc :
1. **Un nouvel installateur** (avec Qt) est publié d'abord, **encore avec l'interface actuelle** : les utilisateurs le réinstallent une fois.
2. L'interface Qt arrive ensuite **par mise à jour normale** ; si Qt est absent (ancienne installation), MiniLab reste sur l'interface actuelle et propose le nouvel installateur. Jamais de blocage.

**Pont immédiat (1.3.0-A) :** en attendant, Edge est lancé avec un profil dédié et sans extensions/synchronisation/tâches de fond (gain de RAM réel, sans risque).

**Comment je teste sans Windows :** ici je n'ai pas d'écran ni de Qt ; je construis donc sur GitHub (Windows et Linux, Qt en mode « offscreen ») : tests automatiques de chaque fenêtre, captures d'écran de chaque écran, vérification des menus clic droit. Le comportement réel sous Windows reste vérifié par votre liste de contrôle, par blocs.

**Objectifs mesurés :** démarrage < 2 s · RAM au repos < 150 Mo · un seul processus visible · fermeture propre sans interaction Edge.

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
| **Applications** | Mini-applications à formulaire : régression/ajustement de courbes, résolution d'équations, équations différentielles, statistiques descriptives et tests, analyse de signal, conversions d'unités, calculatrice matricielle · chacune affiche le résultat, le graphique **et le code .m équivalent** |
| **Affichage** | Thèmes (clair, sombre, contraste élevé), taille du texte, disposition des panneaux, **mode projection**, **mode examen** (aide et suggestions masquées), plein écran |

### Clic droit (menus contextuels) à compléter partout

| Zone | Entrées prévues |
|---|---|
| Éditeur | Couper/Copier/Coller · Annuler/Rétablir · Exécuter la sélection · Aide sur « mot » · Aller à la définition · Commenter/Décommenter · Indenter · Point d'arrêt · Mettre en majuscules/minuscules · Insérer un extrait |
| Fenêtre de commande | Copier · Sélectionner tout · Effacer · Ré-exécuter la commande · Enregistrer la séance en texte |
| Historique | Exécuter · Copier · Insérer dans l'éditeur · Supprimer |
| Variables | Afficher · Modifier · Renommer · Dupliquer · Tracer · Copier le nom · Enregistrer en .mat · Supprimer |
| Onglets de fichiers | Fermer · Fermer les autres · Copier le chemin · Ouvrir le dossier · Ouvrir dans une nouvelle fenêtre |
| Dossiers/fichiers | Ouvrir · Exécuter · Renommer · Nouveau fichier/dossier · Supprimer (avec corbeille) · Copier le chemin · Définir comme dossier courant |
| Figures | Copier l'image · Enregistrer · Zoom · Grille · Légende · Propriétés |
| Documentation | Copier l'exemple · Exécuter l'exemple · Insérer dans l'éditeur |

### Fenêtre des graphiques (refonte)

Fenêtre propre à MiniLab (matplotlib intégré, pas de fenêtre séparée « étrangère ») : barre d'outils MiniLab (zoom, déplacement, mesure, grille, légende), **figures en onglets**, éditeur de propriétés (titres, axes, couleurs, épaisseur, marqueurs), export PNG/SVG/PDF, copie dans le presse-papiers, thème clair/sombre assorti, rotation 3D à la souris.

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

## 6 bis. Taille et position de la fenêtre au lancement

Aujourd'hui MiniLab ne s'en occupe pas : la taille dépend d'Edge (donc du hasard). Comportement prévu :
1. **Première ouverture** : fenêtre centrée sur l'écran, environ 85 % de la zone de travail (sans recouvrir la barre des tâches) ; si l'écran est petit (< 1280 × 720), fenêtre **maximisée**.
2. **Ensuite** : MiniLab **retrouve la dernière taille, la dernière position et l'état maximisé**, mémorisés à la fermeture (et pendant les changements, sans ralentir).
3. **Sécurité** : si l'écran de la dernière fois n'existe plus (écran externe débranché, résolution changée) ou si la fenêtre sortirait de l'écran, retour automatique à la disposition par défaut ; taille minimale imposée (rien d'illisible).
4. **Plusieurs fenêtres** : les suivantes sont décalées en cascade, jamais l'une exactement sur l'autre.
5. Réglage « Au lancement » : retrouver la dernière taille (défaut) / toujours maximisée / toujours taille standard. Mise à l'échelle écran (125 %, 150 %) respectée.
6. Mise en œuvre : avec Edge allégé (étape A) par les options de position et de taille ; avec la fenêtre native (C) directement.

## 6 ter. Paramètres prévus (réorganisés par catégories, avec recherche et « Rétablir »)

| Catégorie | Réglages |
|---|---|
| Général | Langue (automatique/FR/EN) · Au lancement : taille de fenêtre, rouvrir les fichiers et la séance, écran de démarrage · Dossier de travail par défaut · Confirmer avant de quitter avec des fichiers non enregistrés |
| Apparence | Thème (clair, sombre, contraste élevé, automatique) · Taille et police du texte (éditeur, console) · Densité de l'interface · Couleurs de la syntaxe · Mode projection · Animations réduites |
| Éditeur | Indentation (taille, espaces/tabulations) · Numéros de ligne · Retour à la ligne · Coloration des parenthèses · Complétion et suggestions (activer, délai) · Enregistrement automatique (délai) · Fin de ligne · Règle de colonne |
| Exécution | Format d'affichage par défaut (short, long…) · Limite de temps d'un programme · Limite de mémoire · Nombre maximal de lignes de sortie · Afficher le temps d'exécution · Effacer la console avant chaque exécution |
| Graphiques | Thème, taille, résolution d'export, ouverture en onglet ou fenêtre, police, grille par défaut |
| Fichiers | Ouverture des .m par double-clic (même fenêtre/nouvelle/demander) · Associations (.m, .mat) · Dossiers favoris · Fichiers récents (nombre, vider) · Sauvegardes automatiques |
| Aide et apprentissage | Mode examen (aide, suggestions et exemples masqués) · Niveau d'explications des erreurs · Astuces au démarrage |
| Confidentialité et mises à jour | Mode fantôme · Mises à jour (automatique, notifier seulement, jamais) · Rapport d'erreur · Effacer les données locales |
| Avancé | Dossier des données · Journal de diagnostic · Export/import de tous les réglages · Tout réinitialiser · Options d'expérimentation |

## 6 quater. Principe « filet de sécurité » : prévoir l'imprévu

Règle de conception : **aucune situation inconnue ne doit détruire le travail de l'utilisateur ni laisser MiniLab figé ou muet.** Pour tout cas non prévu, le comportement par défaut est : *limiter les dégâts, garder le travail, expliquer, permettre de continuer.*

1. **Isolation** : chaque programme tourne dans son propre fil avec limite de temps, de mémoire et de taille de sortie (réglables). Dépassement → arrêt propre + message clair, jamais un blocage.
2. **Aucune erreur interne ne remonte brute** : tout « bug MiniLab » est attrapé à la frontière (exécution, fenêtre, serveur) et devient un message lisible « Ceci est une erreur de MiniLab, pas de votre programme » + rapport anonyme à copier ; l'application continue.
3. **Le travail est protégé avant tout** : enregistrement automatique des fichiers modifiés (copie de récupération, jamais à la place de l'original), séance restaurée après plantage, écriture de fichiers toujours « atomique » (fichier temporaire puis remplacement), corbeille plutôt que suppression définitive.
4. **Actions dangereuses = confirmation** : `delete`, `rmdir`, `system`, écrasement d'un fichier existant, `clear all` avec variables non enregistrées.
5. **Dégradation douce** : si un composant manque (WebView2/Qt, police, imprimante, écran, droits d'écriture, réseau), MiniLab bascule sur une solution de repli et le dit ; il ne s'arrête pas.
6. **Entrées hostiles ou absurdes** : fichiers énormes, binaires, encodages inconnus, noms interdits, chemins très longs, tableaux démesurés, récursion infinie, sorties infinies → limites et messages ; testés par fuzzing.
7. **Mise à jour** : toujours retour à la version qui marche si quelque chose échoue (déjà en place) ; jamais de mise à jour pendant un calcul.
8. **Journal local lisible** (aucune donnée envoyée) et **mode sans échec** (`--securise`) : démarre sans séance, sans réglages, sans extensions, pour dépanner.
9. **Relecture à chaque version** : une liste « et si… ? » (disque plein, fichier verrouillé, deux fenêtres qui écrivent le même fichier, horloge fausse, nom de dossier accentué, profil Windows avec espace…) transformée en tests automatiques.

## 7. Ce qui manque encore (liste franche)

Annuler/rétablir fiable partout · sauvegarde automatique et récupération après plantage · arrêt d'un calcul long (bouton Stop toujours efficace, délai maximal) · saisies `input`/`keyboard` · dossier courant, `addpath`, explorateur de fichiers intégré · `save`/`load` .mat compatibles · impression et export PDF/HTML d'un script avec ses résultats (« publier ») · raccourcis clavier personnalisables + aide-mémoire · accessibilité (navigation au clavier, contraste, mise à l'échelle écran) · confirmation avant les commandes dangereuses (`delete`, `system`, `rmdir`) · protection contre la mémoire saturée (tableaux démesurés) · console qui reste fluide avec de très longues sorties · diagnostic et journal local · installateurs plus dignes de confiance (signature de code gratuite pour logiciels ouverts, à étudier ; déclaration des faux positifs aux antivirus) · mode d'emploi PDF et guide de démarrage.

## 8. Découpage et ordre

| Étape | Contenu | Livraison |
|---|---|---|
| **1.3.0-A** | Qualité (corpus, tests de chaque bouton, CI Windows) · Edge allégé · double-clic complet (instance unique, choix, Maj) · correctifs | mise à jour ; lanceur seulement avec nouvel installateur |
| **1.3.0-B** | **Installateurs avec Qt** (interface encore actuelle) · système de design (jetons, icônes, nouvelle icône) · Diagnostic | **nouvel installateur** |
| **1.3.0-C** | Interface native : fenêtre principale, éditeur, console, variables, historique, dossiers, menus, clic droit, barre d'état, raccourcis, démarrage et fermeture | mise à jour |
| **1.3.0-D** | Graphiques (fenêtre refaite), onglets Données, Déboguer, Éditeur, Exercices, Affichage (thèmes, projection, examen) | mise à jour |
| **1.3.0-E** | Moteur (N-D, types, table/datetime, fonctions manquantes, performance) · Applications · Calcul · documentation PDF | mise à jour |
| **1.3.0** | Passe finale : cohérence, essais Windows complets, éventuelles corrections, publication | annonce 1.3.0 |

Chaque étape : tests verts → paquet signé par vous → publication → vérification sur une copie neuve.

## Avancement au 10 décembre 2026

**Fait** : moteur (≈ 60 fonctions ajoutées, performances, noms de fichiers cohérents) · outils des onglets Édition, Exécution, Données, Déboguer, Affichage, Aide · historique des versions de fichier · diagnostic intégré · mode examen · option « Économiser la mémoire » · cohérence des libellés, icônes et boîtes de dialogue (testée) · **design** : jetons uniques, jeu d'icônes SVG (139), en-têtes de fenêtres et de panneaux unifiés, erreurs discrètes pendant la frappe, barre d'état, recherche dans les Paramètres, nouvelle icône · guides détaillés des opérateurs, `varargin`/`varargout` · **tables** et **dates** · conformité (LICENCE provisoire, mentions des composants, confidentialité, non-affiliation) · tests automatiques sur Linux et Windows (`tests/tout.py`, `.github/workflows/tests.yml`).

**Reste** : catégories (`categorical`) · tableaux à plus de deux dimensions · export PDF de la documentation · navigateur de plan (outline), aide contextuelle, onglets de figures multiples · icône des fichiers .m alignée sur la nouvelle icône · choix de la licence par l'auteur · vérification sur Windows (`docs/LISTE_CONTROLE_WINDOWS.md`) · rédaction du « Quoi de neuf » 1.3.0 · publication signée.
