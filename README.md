# MiniLab

Petit environnement de calcul en français pour écrire, enregistrer et exécuter des fichiers `.m` :
éditeur coloré, fenêtre de commande, historique, espace de variables, graphiques 2D et erreurs expliquées.

MiniLab prend en charge une **partie** du langage MATLAB, pour l'apprentissage.
Ce n'est pas MATLAB et le projet n'est pas affilié à MathWorks.

## Installer MiniLab 1.2.4

Un compte GitHub (gratuit) est nécessaire pour ces téléchargements, disponibles jusqu'à fin février 2027.
La liste **Artifacts** se trouve en bas de chaque page.

| Système | Page de téléchargement | Installation |
|---|---|---|
| Windows | [MiniLab-Setup](https://github.com/CoderNoo/MiniLab1.2.0/actions/runs/46255510414) | Extraire, puis ouvrir `MiniLab-Setup-1.2.4.exe` |
| Ubuntu, Mint, Debian | [MiniLab-Linux](https://github.com/CoderNoo/MiniLab1.2.0/actions/runs/46300285439) | `sudo apt install ./minilab_1.2.4_amd64.deb` |
| Autres Linux récents | [MiniLab-Linux](https://github.com/CoderNoo/MiniLab1.2.0/actions/runs/46300285439) | Extraire le `.tar.gz`, puis `sh MiniLab-1.2.4/installer.sh` |

Sans compte, avec Python 3.9 ou plus récent : bouton **Code** puis **Download ZIP**, décompresser,
puis `installation\Installer.bat` (Windows) ou `python3 minilab.py` (avec numpy, matplotlib et scipy).

## Mises à jour

Dans MiniLab : **Paramètres > Mises à jour > Vérifier maintenant**.
Dernière version : **1.2.8**. Les installateurs ci-dessus (1.2.4) la reçoivent par cette mise à jour.
Version 1.2.0 seulement : si l'adresse est demandée, indiquer
`https://raw.githubusercontent.com/CoderNoo/MiniLab1.2.0/main/manifest.json`.

## Organisation du dépôt

| Emplacement | Contenu |
|---|---|
| `manifest.json` | Annonce la dernière mise à jour. **Ne jamais le déplacer ni le renommer.** |
| `mises-a-jour/` | Le fichier de la dernière mise à jour |
| `minilab/`, `ui/`, `exemples/`, `minilab.py` | Le programme |
| `installation/` | Scripts Windows (installation avec Python) |
| `outils/`, `.github/` | Fabrication des installateurs et des mises à jour |
| `tests/` | `python tests/test_regression.py` |

Le dépôt doit rester public et garder son nom : les copies installées viennent y chercher leurs mises à jour.

## Vos données

Réglages, historique et fichiers non enregistrés restent sur votre ordinateur. MiniLab n'envoie ni
fichiers ni programmes. Connexions : la recherche de mise à jour (GitHub, ou le site en secours) et, avec votre accord
seulement, les rapports de panne ([détails](docs/CONFIDENTIALITE.md)).

## Licence

Code source disponible sous la licence **PolyForm Noncommercial 1.0.0** : usage non commercial libre (personnel, études,
recherche, enseignement, associations), usage commercial sur accord écrit de l'auteur. Le nom, l'icône et le logo « MiniLab »
ne sont pas concédés. Détails dans [LICENCE.txt](LICENCE.txt) ; composants tiers dans [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
