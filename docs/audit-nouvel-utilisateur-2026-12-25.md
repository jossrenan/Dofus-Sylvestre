# Audit « nouvel utilisateur » — 25 décembre 2026

**Version testée** : commit 5c49509, sur une copie locale servie sous un nom d'hôte de type « site en ligne » (`dofus.localhost`), pour que la page se comporte comme sur GitHub Pages. Sur `127.0.0.1`, la page passe en mode développeur : elle propose le serveur local et ne montre pas la boîte des voix. Données du navigateur effacées avant le test : stockage, caches, service worker.

**Ce qui a été testé** :
- **Page des voix**, sur ordinateur et sur téléphone (375 × 812) : premier affichage, « Écouter un exemple », « Surveiller » sans voix, questions, sécurité et réglages. Aucun partage d'écran ni téléchargement des voix n'a été lancé.
- **Lore** : accueil, carnet de route (étape 1), page des quêtes, un chapitre (XXXVII), la carte des personnages, la recherche, et sur téléphone un chapitre et la galerie (XLII).

**Bilan : rien de bloquant, et les correctifs des audits du 22 et du 24/12 tiennent.**
- **Page des voix** :
  - l'étape 1 (télécharger les voix) est en haut ;
  - « Surveiller » sans voix ouvre la boîte « Il faut d'abord les voix », avec un seul bouton doré ;
  - sur téléphone, un bandeau dit que l'outil se lance depuis un ordinateur.
- **Lore** : les parties totalisent bien 49 chapitres, il n'y a aucune erreur dans la console, et les tableaux deviennent des fiches lisibles sur téléphone.

## À corriger

1. **Le héros est donné pour le Dieu mort, comme un fait** (gravité moyenne).
   - Constat : la carte des personnages affiche « Le héros, le Dieu mort », et la légende du schéma du chapitre XXXIV dit « Ce que les quêtes révèlent du héros, le Dieu mort ». Or les chapitres (XXVI, XXXII, XXXIV) et le carnet restent au conditionnel : Draconiros refuse de trancher.
   - Où : `sources/site/index.html` l.555 (carte) et l.1160 (légende du schéma 26).
   - Correctif : « Le héros, peut-être le Dieu mort » et « Ce que les quêtes laissent entendre du héros : serait-il le Dieu mort ? ».

2. **Carnet, étape 1 : une question arrive après « Et ensuite, je vais où ? »** (mineur).
   - Constat : « Qui sont ces esprits qui traînent sur Incarnam ? », ajoutée au lot 17, est la dernière question de l'étape. Elle suit celle qui envoie vers l'étape suivante.
   - Correctif : la placer après « Pourquoi dit-on qu'Incarnam repose sur un dragon ? », avec les autres questions sur Incarnam.

3. **Furye est « Gardienne d'Amakna » dans la galerie, et « Gardienne de l'Ouest d'Amakna » au chapitre XII** (mineur).
   - Correctif : reprendre le titre du jeu dans la galerie (XLII).

4. **« Écouter un exemple » a échoué dans le navigateur de test** (à vérifier).
   - Constat : le message « L'exemple n'a pas pu être lu par ce navigateur. » s'affiche, alors que trois voix Microsoft sont listées. Le navigateur intégré ne joue probablement pas la synthèse vocale, et ce n'est sans doute pas un défaut du site. Le message reste ensuite affiché, même après le clic sur « Surveiller ».
   - Correctif : vérifier dans Chrome. Effacer le message au clic suivant, et proposer « Télécharger les voix » à la place.

5. **Compteur public « Voix téléchargées 1 fois »** (mineur).
   - Constat : affiché bas sur la page, ce chiffre de lancement peut donner l'impression d'un site abandonné.
   - Correctif : ne l'afficher qu'à partir d'un seuil, par exemple 50.

6. **Menu du lore sur téléphone : « Voix » coupé au bord droit** (mineur).
   - Constat : la barre défile, mais rien n'indique qu'il y a une suite.
   - Correctif : réduire les espaces entre les onglets ou ajouter un fondu sur le bord.

7. **Recherche : les quêtes passent avant le chapitre** (mineur).
   - Constat : pour « Nascherite », les trois premiers résultats sont des quêtes, et le chapitre XXXVII n'arrive qu'en quatrième. Celui qui cherche « qui est X » attend d'abord le chapitre ou la galerie.
   - Correctif : classer d'abord les chapitres et la galerie dont le titre ou un intertitre contient le mot, puis les quêtes.

8. **Les personnages ajoutés à la galerie ne sont pas sur la carte des personnages** (au choix).
   - Constat : les cinq dragons des Dofus, Pandora, Joris, Ilyzaelle et Karon sont dans la galerie (XLII), pas sur la carte.
   - Correctif : les ajouter à la carte, avec une fiche courte et sans spoiler, ou laisser la carte resserrée sur les personnages principaux.

## Vu et correct

- **Page des voix** :
  - questions et sécurité claires (empreinte SHA-256, compteur expliqué, contact « /w Jojotora ») ;
  - « Réglages » ne montre que « Voix du site » et « Voix de l'ordinateur (démo) » : le serveur local reste caché en ligne.
- **Lore** :
  - la page des quêtes compte 45 suites et 233 quêtes, chacune avec son chapitre et ses niveaux ;
  - chapitre : sommaire latéral, temps de lecture, « Écouter le chapitre », chapitres précédent et suivant ;
  - la carte des personnages se déplie, et la liste « Choisir un personnage » marche au clavier ;
  - la recherche (Ctrl+K) trouve les noms propres et surligne le mot.
