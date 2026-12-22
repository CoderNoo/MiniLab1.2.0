# Composants libres utilisés par MiniLab / Open-source components used by MiniLab

MiniLab embarque ou utilise les logiciels libres ci-dessous. Chacun reste la propriété de ses auteurs et
reste soumis à sa propre licence, dont le texte complet accompagne le composant (dossier `dist-info` du
paquet installé) et est disponible sur son site officiel. Les licences listées sont celles annoncées par
chaque projet ; **à revérifier sur les versions réellement embarquées avant chaque publication d'un installateur**
(`pip show -f <paquet>`, fichier `LICENSE`).

MiniLab bundles or uses the free software below. Each remains the property of its authors under its own
licence, whose full text ships with the component (`dist-info` folder) and on its official site. Licences are
those announced by each project; **re-check them against the versions actually bundled before every installer release**.

| Composant | Rôle dans MiniLab | Licence annoncée |
|---|---|---|
| Python | Langage d'exécution | Python Software Foundation License |
| NumPy | Calcul numérique | BSD 3-Clause |
| SciPy | Algorithmes scientifiques | BSD 3-Clause |
| Matplotlib | Graphiques | Matplotlib License (de type PSF/BSD) |
| contourpy | Courbes de niveau (Matplotlib) | BSD 3-Clause |
| cycler | Cycles de styles (Matplotlib) | BSD 3-Clause |
| fonttools | Polices (Matplotlib) | MIT |
| kiwisolver | Mise en page (Matplotlib) | BSD 3-Clause |
| packaging | Versions (Matplotlib) | Apache 2.0 ou BSD 2-Clause |
| Pillow | Images (Matplotlib) | MIT-CMU (HPND) |
| pyparsing | Analyse de texte (Matplotlib) | MIT |
| python-dateutil | Dates (Matplotlib) | Apache 2.0 / BSD 3-Clause |
| six | Compatibilité (python-dateutil) | MIT |
| SymPy *(extension facultative, téléchargée à la demande)* | Calcul symbolique | BSD 3-Clause |
| mpmath *(extension facultative, téléchargée à la demande)* | Arithmétique précise (SymPy) | BSD 3-Clause |

Le navigateur (Microsoft Edge, Google Chrome ou Chromium) n'est **pas** distribué avec MiniLab : MiniLab
utilise celui déjà installé sur l'ordinateur, selon sa propre licence.

MiniLab est un logiciel indépendant, non affilié à The MathWorks, Inc. Matlab est une marque déposée de
The MathWorks, Inc. / MiniLab is independent software, not affiliated with The MathWorks, Inc.
