# MiniLab : idées pour la suite

Établi le 18 décembre 2026 à partir de trois sources : un test des fonctions Matlab courantes (241 testées, 69 absentes de MiniLab), la fiche officielle du Live Editor de MathWorks, et un comparatif des alternatives gratuites à Matlab (Octave, Scilab, Python, Julia, SageMath, R, OpenModelica).

Règles qui bornent le choix : tout reste local (ni compte, ni cloud, ni télémétrie), les mises à jour restent signées, MiniLab est d'abord pour celui qui débute.

## Ce que MiniLab fait déjà mieux que les alternatives

- Une seule fenêtre : éditeur, console, variables, graphiques, débogueur, documentation.
- Des erreurs expliquées en français, avec un conseil sur la ligne fautive.
- Des exercices corrigés et un mode examen.
- Octave n'ouvre pas tous les fichiers Matlab et Scilab demande de vérifier les .m convertis : MiniLab vise « un fichier créé d'un côté s'ouvre de l'autre ».

## Les idées, classées

| # | Idée | Pour qui | Effort | Pourquoi maintenant |
|---|------|----------|--------|---------------------|
| 1 | **Pack statistiques et probabilités** : `normpdf`, `normcdf`, `norminv`, `binopdf`, `poisscdf`, `tinv`, `chi2cdf`, `ttest`, `ttest2`, `anova1`, `boxplot` | étudiants de probabilités et de statistiques | petit | ces fonctions manquent aujourd'hui et servent dès le premier cours de probabilités |
| 2 | **Carnet** (version simple du Live Editor) : sections `%%`, texte et équations, résultats et graphiques sous chaque section, export PDF ou HTML | tous, et devoirs à rendre | moyen à grand | le Live Editor est ce que Matlab propose de plus attirant pour apprendre ; l'export PDF répond aux devoirs |
| 3 | **Données dans le dossier courant** : voir les .csv/.txt/.xlsx, assistant d'importation avec aperçu, `jsondecode`/`jsonencode` | tous | petit à moyen | aujourd'hui le dossier n'affiche que les .m, donc un fichier de données est invisible |
| 4 | **Mathématiques symboliques** : `syms`, `diff`, `int`, `solve`, `simplify`, `expand`, `subs` | analyse, algèbre | grand | très demandé ; dépend du choix d'une bibliothèque (voir « Décisions ») |
| 5 | **Mode enseignant et exercices partagés** : un fichier d'exercice avec tests de correction, que l'élève exécute hors ligne, avec un rapport à rendre | enseignants, groupes | moyen | prolonge les 13 exercices actuels, sans compte ni serveur |
| 6 | **Parcours d'initiation** : 10 leçons courtes avec vérification automatique (équivalent d'Onramp) | débutants | moyen | la cible première du projet |
| 7 | **Figures interactives** : zoom, déplacement, lecture des valeurs, rotation 3D, export PNG/SVG/PDF, copie | tous | moyen | « les graphiques doivent être soignés » ; c'est ce qu'on attend d'une figure Matlab |
| 8 | **Réglages interactifs** : curseurs liés à une variable, la figure se met à jour | débutants, enseignants | moyen | équivalent simple des commandes interactives du Live Editor |
| 9 | **Signal et automatique** : `tf`, `step`, `bode`, `nyquist`, `butter`, `freqz`, `findpeaks`, `smoothdata`, `detrend` | ingénierie | moyen | scipy est déjà présent |
| 10 | **Images** : `imread`, `imshow`, `imwrite` | traitement d'images | moyen | demande courante, absente aujourd'hui |
| 11 | **Profileur** : `profile on`, rapport des lignes lentes | initiés | petit à moyen | apprend à optimiser |
| 12 | **Boîtes de dialogue** : `inputdlg`, `uigetfile`, `uiputfile`, `waitbar` | scripts interactifs | petit | scripts Matlab courants qui échouent |
| 13 | **Fichiers .mat** : lecture et écriture vérifiées en versions 5 et 7 | échanges avec Matlab | petit | Octave échoue sur le format v7.3 ; à tester chez nous et à annoncer honnêtement |
| 14 | **Audio et animation** : `sound`, `audioread`, `getframe`, `VideoWriter`, `animatedline` | enseignement de la physique | moyen | à garder pour plus tard |

## Qualité et confiance (à faire en parallèle)

1. Tester sur un vrai PC Windows avec `docs/LISTE_CONTROLE_WINDOWS.md`.
2. Trois débutants qui testent (`docs/TEST_UTILISATEURS.md`).
3. Lancer le banc de référence Matlab (`outils/reference_matlab.m`) et corriger les écarts d'affichage.
4. Signature de l'installateur : Windows affiche un avertissement tant qu'il n'est pas signé ; envoi de l'.exe à Microsoft pour analyse en attendant.
5. Accessibilité : usage au clavier seul, lecteur d'écran, contrastes en thème sombre.
6. Afficher les licences des bibliothèques embarquées (numpy, scipy, matplotlib) dans l'application.

## Conformité à garder sous les yeux

- Recherche de marque pour « MiniLab » avant toute communication large.
- Texte complet de PolyForm dans `LICENSE`.
- Mention de non-affiliation à MathWorks conservée sur le site et dans l'application.
- Ne pas reproduire le format `.mlx`, des exemples ni la documentation de MathWorks : écrire les nôtres.
- Toute fonction qui contacte Internet doit être décrite sur la page de confidentialité.

## Décisions à prendre

- **Symbolique** : embarquer une bibliothèque de calcul symbolique (licence BSD, mais installateur plus lourd de plusieurs dizaines de Mo) ou écrire un petit moteur limité aux dérivées et intégrales simples.
- **Carnet** : fichier `.m` avec sections `%%` (compatible Matlab) ou format dédié (plus riche, mais non ouvrable dans Matlab). Je recommande le `.m` avec sections, par cohérence avec l'objectif d'échange.

## À ne pas faire (choix assumés)

- Compte, cloud, assistant en ligne, statistiques d'usage : contraire à « local uniquement » et source de risques juridiques.
- Cloner Simulink ou les toolboxes spécialisées : hors de portée d'un projet individuel.
- Copier l'apparence ou les noms internes de Matlab au-delà de la compatibilité des commandes.

## Sources

- MathWorks, [Live Editor](https://www.mathworks.com/products/matlab/live-editor.html)
- Engineers Planet, [7 Best Free Alternatives to MATLAB for Engineering Students](https://engineersplanet.com/7-best-free-alternatives-to-matlab-for-engineering-students/)
- Octave, [Differences between Octave and Matlab](https://wiki.octave.org/Compatibility) (résultat de recherche, page non lue)
