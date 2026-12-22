# Extensions facultatives de MiniLab

Une extension est un gros morceau de fonctions (ex. le calcul symbolique, ≈ 4 Mo) qui **n'est pas** dans le zip de base :
MiniLab la propose quand un programme appelle une de ses fonctions, ou dans Paramètres > Extensions.

## Publier une extension (à faire par vous, Claude ne peut ni signer ni créer de « release »)
1. `python3 outils/construire_extension.py <dossier des .whl> <dossier de sortie>` (SymPy 1.14.0 + mpmath 1.3.0 pour « symbolique »). La fabrication est reproductible : même entrée, même SHA-256.
2. Ouvrez `outils/signature.html`, signez `symbolique.json` comme un manifeste (même clé, même procédure). Vérifiez que `sha256` correspond au zip.
3. Sur GitHub : Releases > nouvelle release, **tag `ext-symbolique-1.0`**, joignez `MiniLab_ext_symbolique_1.0.zip`. Le nom et le tag doivent être exactement ceux de l'`url` du fichier signé.
4. Copiez le `symbolique.json` signé dans le dossier `extensions/` du dépôt, puis commit et push.

## Les cinq barrières (voir `minilab/extensions.py`)
1. **Signature** de l'auteur + SHA-256 de l'archive + adresse imposée (`releases/download/ext-<id>`) : un dépôt piraté sans votre clé ne passe pas.
2. **Forme de l'archive** : noms de fichiers stricts, pas de lien ni de fichier binaire, tailles réelles mesurées (anti-bombe), permissions toutes refusées, liste d'empreintes exacte, version jamais en arrière, liste de révocation.
3. **Analyse du code** (AST) : imports, appels et attributs dangereux refusés ; seule exception, quelques fichiers SymPy/mpmath reconnus à leur empreinte exacte.
4. **Processus isolé** : environnement vide, dossier temporaire dédié, crochet d'audit Python qui coupe le processus à la première tentative d'écriture hors dossier, lecture hors zone autorisée, lancement de programme, connexion réseau ou code natif.
5. **Protocole de données seulement** : MiniLab n'exécute jamais ce que renvoie l'extension, il valide un arbre de données.

Un blocage met l'extension en **quarantaine**, affiche un message clair et s'inscrit dans le journal local (`securite.log`).

## Limites connues (honnêteté)
- Une protection écrite en Python n'est pas un bac à sable du système d'exploitation : la signature reste la défense principale, les autres barrières limitent les dégâts si elle était contournée.
- Mode examen : extensions refusées. Mode fantôme : aucun téléchargement (installation possible depuis un fichier signé).
- Comportement du processus isolé sous Windows : à confirmer sur un vrai PC (`docs/LISTE_CONTROLE_WINDOWS.md`).
