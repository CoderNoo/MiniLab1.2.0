# Liste de contrôle Windows (10 minutes) — à passer avant de partager une version

À faire sur un vrai PC Windows, car les tests automatiques ne remplacent pas Windows.

## Installation
1. Télécharger l'installateur depuis la page « Releases » (jamais depuis un message transféré).
2. Comparer l'empreinte : dans PowerShell, `Get-FileHash .\MiniLab-Setup-X.Y.Z.exe` doit donner la valeur écrite dans la publication.
3. Lancer l'installateur. Si Windows affiche un avertissement : « Informations complémentaires » → « Exécuter quand même ». Noter si le message change d'une version à l'autre.
4. Vérifier : MiniLab apparaît dans le menu Démarrer et dans « Applications installées ».

## Premier lancement
5. La fenêtre s'ouvre en moins de 10 secondes ; la visite guidée apparaît.
6. Écrire `x = 1:5; plot(x, x.^2)` : le graphique s'ouvre.
7. Cliquer dans l'éditeur à plusieurs endroits et taper : le curseur clignotant est exactement au bon endroit (aussi avec la mise à l'échelle de l'écran à 125 % et 150 %).
8. Ouvrir la documentation (F1 sur `plot`) : exemples et résultats visibles.

## Travail et sécurité
9. Écrire un script, ne pas l'enregistrer, fermer MiniLab brutalement (gestionnaire des tâches) : au relancement le travail est retrouvé.
10. `while true, end` puis bouton Stop : l'exécution s'arrête en moins de 2 secondes.
11. Ouvrir un fichier dont le chemin contient des accents et des espaces.

## Mise à jour
12. Paramètres → Chercher une mise à jour : la fenêtre indique la version disponible ; après installation et redémarrage la nouvelle version s'affiche et le travail est conservé.
13. Antivirus : analyser l'installateur sur virustotal.com (envoyer le fichier tel quel) et noter les moteurs qui le signalent. Si un moteur le signale, déclarer un faux positif auprès de son éditeur.

Noter tout écart (capture d'écran sans information personnelle) pour la version suivante.

## Fichiers .m (1.2.9)
- [ ] Après l'installation (case « Associer les fichiers .m » cochée), les fichiers .m ont l'icône « page cornée avec .m » (et non celle de MiniLab) dans l'Explorateur, le Bureau et la boîte Ouvrir.
- [ ] Double-clic sur un .m : MiniLab s'ouvre avec le fichier dans un onglet ; si MiniLab est déjà ouvert, le fichier arrive dans la fenêtre existante sans nouvelle fenêtre.
- [ ] Clic droit > Ouvrir avec : MiniLab figure dans la liste.
- [ ] Paramètres > Séance > « Fichier .m ouvert depuis l'Explorateur » : essayer « Dans une nouvelle fenêtre » et « Me demander à chaque fois ».
- [ ] Glisser un ou plusieurs .m depuis l'Explorateur dans la fenêtre : un cadre « Déposez » apparaît, les fichiers s'ouvrent en onglets.
- [ ] Glisser un .m sur l'icône MiniLab (Bureau / barre des tâches) : il s'ouvre.
- [ ] Chemin avec accents, espaces et OneDrive : mêmes résultats.
- [ ] Désinstallation : les icônes des .m reviennent à l'icône par défaut.
