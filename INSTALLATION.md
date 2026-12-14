# Voix des PNJ : installation complète

Pendant que vous jouez à Dofus, les bulles de dialogue sont lues à voix haute, avec une voix propre à chaque personnage. L'installation complète donne **33 voix claires** (10 françaises et 23 à léger accent étranger), dont les plus naturelles, et des **touches qui marchent pendant le jeu** (passer une phrase, vider la file). Tout reste sur votre ordinateur.

Il faut **Windows 10 ou 11**. Aucun droit administrateur n'est demandé.

> Envie d'essayer d'abord sans rien installer ? Sur la page « Voix des PNJ » du site, cliquez sur « Activer les voix dans le navigateur » (9 voix).

## 1. Télécharger le projet

**[Télécharger le projet (zip)](https://github.com/jossrenan/Dofus-Sylvestre/archive/refs/heads/main.zip)**, environ 1 Mo.

Vous pouvez aussi passer par le bouton vert **Code**, en haut de la page GitHub, puis **Download ZIP**.

## 2. Décompresser

Faites un clic droit sur le fichier téléchargé, puis **Extraire tout**. Choisissez par exemple le dossier Documents.

Gardez ensuite le dossier à cet endroit : les voix en dépendent.

## 3. Lancer l'installation

Dans le dossier, double-cliquez sur **Installer.bat**.

- Si Windows affiche « Windows a protégé votre ordinateur », cliquez sur **Informations complémentaires**, puis **Exécuter quand même**.
- L'installation télécharge Python (si besoin), les bibliothèques et les voix. Comptez **10 à 20 minutes** : environ **950 Mo à télécharger** (1,5 Go sur le disque).
- À la fin, répondez **O** pour que les voix démarrent avec Windows (conseillé).

## 4. Jouer

Le site s'ouvre dans le navigateur (Edge ou Chrome). Ensuite :

1. Ouvrez l'onglet **Voix des PNJ**.
2. Lancez Dofus.
3. Cliquez sur **Surveiller la fenêtre Dofus**, choisissez la fenêtre du jeu, puis cliquez sur **Partager**.
4. Parlez à un PNJ : la bulle est lue à voix haute.

Les fois suivantes, ouvrez le site avec **Lancer_le_site.bat** (dans le dossier), puis cliquez sur « Surveiller la fenêtre Dofus ».

## En cas de problème

- Relancez **Installer.bat** : ce qui est déjà installé est gardé.
- Si le problème revient, envoyez le fichier **installation.log** (dans le dossier). Si ce sont les voix qui ne parlent pas, envoyez plutôt **tts-server\serveur.log**.

## Désinstaller

1. Double-cliquez sur **Desinstaller.bat**.
2. Supprimez le dossier.

Python reste installé. Vous pouvez le retirer depuis Paramètres, puis Applications.

---

Projet de fan, non officiel. Dofus et ses personnages appartiennent à Ankama.
