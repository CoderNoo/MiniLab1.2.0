# Mise en règle de MiniLab (conformité) — état au 10 décembre 2026

> Ce document n'est pas un avis juridique. Il liste les points de vigilance d'un logiciel distribué publiquement
> et ce qui est déjà fait. En cas de doute sérieux (vente, entreprise, publicité, IA), consultez un juriste.

## Pourquoi les règles sur « les applications d'IA » touchent peu MiniLab
Les lois récentes (par exemple le règlement européen sur l'IA) visent les systèmes d'intelligence artificielle : modèles,
décisions automatisées, traitement de données de personnes. MiniLab est un calculateur **local**, sans IA, sans compte,
sans collecte de données. **À refaire dès que l'on ajoute** : de l'IA, des comptes, des statistiques d'usage, un paiement,
ou un service en ligne.

## Fait
| Point | Où |
|---|---|
| Marque MATLAB : mention « non affilié à The MathWorks » | site (pied de page), README, **Aide > À propos**, LICENCE.txt |
| Composants libres : liste et licences | `THIRD_PARTY_NOTICES.md` (copié par l'installateur Windows) |
| Confidentialité : texte clair et exact | `docs/CONFIDENTIALITE.md` |
| Aucune donnée personnelle collectée, aucun traceur | vérifié par les tests de sécurité de session |
| Mises à jour signées avec les clés de l'auteur | `docs/SECURITE.md` |

## À décider par l'auteur (je ne choisis pas à sa place)
1. **Licence de MiniLab : décidée le 10 décembre 2026** — « libre sous contraintes » : **PolyForm Noncommercial 1.0.0**
   (usage non commercial seulement) + clause de **protection du nom, de l'icône et du logo** MiniLab (voir `LICENCE.txt`).
   Le texte officiel n'est pas recopié dans le dépôt : `LICENCE.txt` y renvoie par son adresse officielle, ce que la licence
   permet. **À faire par l'auteur** : (a) lire le texte officiel une fois ; (b) ajouter à GitHub (Settings du dépôt) le fichier
   `LICENSE` avec le texte complet si l'on veut que GitHub l'affiche ; (c) noter que les versions déjà publiées (≤ 1.2.9)
   n'avaient pas de licence : la nouvelle s'applique à partir de la 1.3.0. Ce choix n'est pas une licence « open source »
   au sens strict (l'usage commercial est interdit) : à écrire ainsi sur le site (« code source disponible »).
2. **Nom « MiniLab »** : chercher qu'il n'existe pas déjà comme marque dans le domaine du calcul scientifique (registres
   de marques, moteurs de recherche) avant de le promouvoir davantage.
3. **Site et pays visés** : si MiniLab est proposé commercialement ou avec de la publicité, ajouter des mentions légales
   (éditeur, contact) selon le pays de l'auteur.

## Avant chaque publication d'installateur
- Vérifier les licences des paquets réellement embarqués (`pip show -f paquet`) et mettre à jour `THIRD_PARTY_NOTICES.md`.
- Ne pas copier de texte ni d'images de la documentation MATLAB : les fiches de MiniLab sont écrites par nous.
- Ne pas utiliser le logo ni le nom MATLAB comme nom de produit ; « compatible avec les fichiers .m » est accepté.
