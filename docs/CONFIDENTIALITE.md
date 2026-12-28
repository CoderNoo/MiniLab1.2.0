# Confidentialité de MiniLab / MiniLab privacy

**En bref : tout reste sur votre ordinateur.**

- MiniLab ne demande **aucun compte** et n'a **aucun service en ligne** qui vous suive.
- Aucune **télémétrie**, aucune statistique d'usage, aucun traceur, aucune publicité.
- Vos programmes, vos données et vos réglages sont enregistrés **uniquement** dans le dossier de données de MiniLab
  sur votre ordinateur (visible dans Aide > À propos). Vous pouvez les supprimer à tout moment.
- **Deux accès réseau seulement**, tous deux coupés par le « mode fantôme » :
  1. la recherche de mises à jour, sur GitHub, ou sur le site de MiniLab (Vercel) si GitHub ne répond pas.
     La signature de l'auteur est vérifiée avant toute installation ;
  2. les **rapports de panne**, seulement si vous les acceptez.

Sous Windows, une copie posée par l'installateur lit aussi sur GitHub la description de l'installateur en même temps que la recherche de mises à jour. L'installateur lui-même n'est téléchargé qu'avec votre accord. Le mode fantôme bloque les deux.

## Rapports de panne

Quand MiniLab lui-même tombe en panne (pas quand votre programme contient une erreur), un rapport est gardé sur votre
ordinateur. La fenêtre vous montre son contenu exact et vous laisse choisir : envoyer, ne pas envoyer, ou toujours envoyer
(réversible dans Paramètres > Confidentialité, où l'on peut aussi tout effacer).

- **Contenu :** version de MiniLab, système (par exemple « Windows 11 »), version de Python, type d'erreur, et les fichiers,
  lignes et fonctions **du code de MiniLab** concernés. Aucun message d'erreur, programme, fichier, nom de variable,
  nom d'utilisateur ni identifiant d'installation.
- **Destination :** un espace privé hébergé par Vercel, lisible seulement par l'auteur. L'hébergeur voit votre adresse IP,
  comme pour toute page web ; MiniLab ne l'enregistre pas dans le rapport.
- **Durée :** suppression automatique après 90 jours.
- **Retour :** MiniLab n'exécute jamais rien venant de ce serveur. Une correction n'arrive que par une mise à jour signée.
- **Mode examen et mode fantôme :** aucun envoi.

- MiniLab ne contient **pas d'intelligence artificielle** et n'envoie vos données à aucun modèle.

**In short: your work stays on your computer.** No account, no usage telemetry, no tracking, no ads. Two network
accesses only, both disabled by ghost mode: the update check (GitHub, or MiniLab's site if GitHub does not answer; the
author's signature is verified before installing) and crash reports, sent only with your consent. A report holds the
MiniLab version, operating system, error type and the lines of MiniLab's own code involved; never your programs, files,
variable names or user name. It goes to a private space hosted by Vercel (which sees your IP address) and is deleted
after 90 days. MiniLab never executes anything received from it. MiniLab contains no artificial intelligence.
