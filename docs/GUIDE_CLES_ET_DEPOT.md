# Guide : clés de signature, antivirus et déménagement du dépôt

Ce guide est écrit pour le responsable du projet. Il répond à trois risques : perdre une clé, être signalé à tort par un antivirus, casser les mises à jour en changeant l'adresse du dépôt.

## 1. Les deux clés (à lire une fois)

| Clé | Rôle | Où la garder |
|---|---|---|
| **Clé de signature** | Signe chaque `manifest.json`. Sans signature valide, aucune copie de MiniLab n'installe la mise à jour. | Fichier chiffré, 2 copies (voir ci-dessous) |
| **Clé de secours** | Hors ligne. Sert uniquement à remplacer la clé de signature (rotation) ou à déclarer une adresse de repli. | Hors ligne : clé USB rangée en lieu sûr + copie chiffrée dans un cloud privé |

Les **clés publiques** sont dans le programme (`minilab/signature.py`) : elles ne sont pas secrètes. Seules les clés **privées** comptent.

### Sauvegarde (à faire maintenant)
1. Exporte chaque clé privée avec `outils/signature.html` (hors ligne, rien n'est envoyé).
2. Chiffre le fichier avec un mot de passe long (gestionnaire de mots de passe ou 7-Zip, AES-256).
3. Mets **deux copies** à deux endroits distincts hors du PC : clé USB et cloud privé (mot de passe 2FA activé).
4. Note le mot de passe **ailleurs que dans le même endroit** que le fichier (papier, gestionnaire).
5. Une fois par trimestre : ouvre la copie et vérifie qu'elle se déchiffre.

### Si la clé de signature fuit ou est perdue
- **Perdue** (mais pas volée) : la clé de secours signe une *rotation* (nouvelle clé de signature + numéro de série supérieur). Les copies de MiniLab l'acceptent automatiquement à la prochaine vérification.
- **Volée** : même procédure, immédiatement, puis publie une note dans « Quoi de neuf » et sur le site.
- **Clé de secours perdue ou volée** : aucune rotation n'est possible. Il faut alors publier une nouvelle version de MiniLab contenant de nouvelles clés publiques, que les utilisateurs devront **réinstaller** (installateur). C'est pourquoi la clé de secours est la plus protégée.

### À ne jamais faire
Ne mets jamais une clé privée dans le dépôt, dans une conversation, ni dans un mail. Active l'authentification à deux facteurs sur le compte GitHub : la signature protège les mises à jour, mais pas le compte.

## 2. Antivirus et SmartScreen

MiniLab est empaqueté avec PyInstaller, que certains antivirus signalent à tort. Plan, sans payer de certificat pour l'instant :
1. **Avant chaque publication**, envoie `MiniLab-Setup.exe` pour analyse comme « faux positif » à Microsoft (https://www.microsoft.com/wdsi/filesubmission) puis aux éditeurs qui le signalent (formulaires publics sur leurs sites).
2. Compare l'empreinte SHA-256 publiée sur le site (la page `verifier.html` permet de le faire sans rien envoyer).
3. Garde la page « Windows m'avertit » du site à jour avec des captures.
4. Publie le code source et la liste des dépendances (déjà fait : `THIRD_PARTY_NOTICES.md`).
5. **Plus tard**, quand il y aura de vrais utilisateurs : certificat de signature de code (plusieurs centaines de dollars par an) ou signature via un service d'éditeur de confiance. C'est la seule solution durable contre SmartScreen.

## 3. Changer le nom ou l'adresse du dépôt

Risque : les copies existantes cherchent leurs mises à jour à `https://raw.githubusercontent.com/CoderNoo/MiniLab1.2.0/main/manifest.json` (`minilab/donnees.py`) et n'acceptent que des fichiers venant de cette adresse (`OFFICIAL`, `minilab/maj.py`), sauf une **adresse de repli signée par la clé de secours**.

Procédure sûre (à tester sur une copie de dépôt avant de l'appliquer) :
1. Crée le nouveau dépôt `MiniLab` ; **ne renomme pas** l'ancien et ne le supprime pas.
2. Dans la nouvelle version (ex. 1.3.1), mets la nouvelle adresse dans `UPDATE_URL` et `OFFICIAL`, et publie-la dans l'ancien dépôt (les copies existantes la reçoivent comme une mise à jour normale).
3. Dans le manifeste de cette version, ajoute l'annonce `repli` : `{"url": "https://github.com/<compte>/MiniLab/releases/download/", "signature": <signature de la clé de secours>}`. Cela autorise le téléchargement du zip depuis le nouveau dépôt.
4. Garde l'ancien dépôt en ligne et à jour avec un manifeste pointant vers la nouvelle version, **au moins 12 mois**, pour que les copies tardives passent aussi.
5. Mets à jour le site (`REPO` dans `outils/generer_site.py`), les installateurs et le README, puis relance les tests (`tests/test_versions.py`, `tests/test_signature.py`).
6. Seulement ensuite, communique la nouvelle adresse.

Un renommage direct sur GitHub crée une redirection automatique, mais elle disparaît si un nouveau dépôt reprend l'ancien nom : ne t'y fie pas.
