# Audit « nouvel utilisateur » du site — 22 décembre 2026

Site testé en ligne (version du commit 6143c19, identique au build local). Quatre sources :
- l'essai de la page des voix (17 constats) ;
- l'audit du code (40 constats) ;
- l'essai du lore (13 constats) ;
- le téléphone, le clavier et le lecteur d'écran (13 constats).

Les constats importants ont été revérifiés un par un, dans le code ou dans le navigateur, en cherchant à les réfuter. Les doublons sont fusionnés ci-dessous.

**Bilan : rien de bloquant.** Un nouveau venu comprend le site et peut s'en servir. Les vrais risques sont ailleurs :
- il ne voit pas le téléchargement des voix, qui est l'étape 1 ;
- il joue sans le savoir avec les voix de démonstration ;
- sur téléphone, il tombe sur une erreur obscure.

## À corriger en priorité (page des voix)

1. **Le téléchargement des voix est introuvable alors que c'est l'étape 1.** Le bouton se trouve après les 9 questions de la FAQ, environ 2,5 écrans plus bas. Le seul gros bouton du haut est « Surveiller » (l'étape 3). Le statut affiche « Prêt. » avant tout téléchargement. *Confirmé dans le code et au clavier.*
   → Tant que les voix manquent, mettre « Télécharger les voix (77 Mo) » dans le panneau « En jeu », au-dessus de « Surveiller ». Remplacer « Prêt » par « Étape 1 : téléchargez les voix ».
2. **« Surveiller » sans voix téléchargées lit avec les voix de l'ordinateur, sans le dire.** *Confirmé (`index.html`, `speakNext` → `speakBrowser`).*
   → Proposer le même choix que dans le lore : « Télécharger les voix et commencer » ou « Continuer avec les voix de l'ordinateur ».
3. **Sur téléphone, rien ne dit clairement « outil pour PC ».** La seule mention est « Sur ordinateur, avec Chrome… », en petit. Sur un téléphone sans partage d'écran, « Surveiller » afficherait une erreur technique (« TypeError : … getDisplayMedia is not a function »), suivie d'un conseil faux. *Confirmé dans le code (l. 555, appel sans test).*
   → Si le partage d'écran n'existe pas, afficher un bandeau « Cet outil se lance depuis un ordinateur, à côté de Dofus », griser « Surveiller » et mettre la démo en avant.
4. **Stockage plein ou navigation privée : le téléchargement de 77 Mo se relance seul à chaque visite.** L'échec d'enregistrement est ignoré (`cache.put` dans un `catch` vide), mais la page note quand même « voix téléchargées ». *Confirmé (l. 1601, 1687, 2063).* Cela contredit « Rien n'est téléchargé tant que vous n'avez pas cliqué ».
   → En cas d'échec, ne pas poser le drapeau et afficher « Espace insuffisant (ou navigation privée) : les voix ne peuvent pas être gardées ».
5. **Aucun contact sur la page des voix.** Le lore affiche pourtant « /w Jojotora ». C'est sur la page des voix que les problèmes arrivent. *Confirmé.*
   → Reprendre la même ligne : pied de page, FAQ « Ça ne marche pas ? », à côté de « Bulle non repérée ? ».
6. **Des chiffres qui se contredisent :**
   - le compteur affiche « 77 / 71 Mo », sur les deux pages. Cause : GitHub Pages compresse le modèle, et le total est pris sur la taille compressée ;
   - le poids réel est d'environ 83 Mo (moteur de voix compris), plus environ 8 Mo de lecture d'image à la première surveillance ;
   - le lore annonce « 26 voix avec l'installation complète », la page des voix 11 voix et aucune installation.

   *Tout confirmé.*
   → Prendre 77,1 Mo comme total, annoncer « environ 85 Mo » et corriger la carte du lore.
7. **Annuler le téléchargement promet une reprise qui n'existe pas** : il repart de zéro. *Confirmé.*
   → « Téléchargement annulé : il recommencera depuis le début. »
8. **Restes du « serveur local »** : option grisée « Serveur local (Pocket TTS + Piper) », phrase « donne les voix les plus naturelles », raccourcis « grâce au serveur local ». *Partiel : l'option est grisée en ligne et le message sur le .bat n'apparaît pas.*
   → Retirer ces trois éléments du site hébergé.
9. **« Tout se passe sur votre ordinateur », mais DofusDB est contacté dès l'ouverture**, pour le logo (et pour le nom du PNJ pendant le jeu). *Confirmé (l. 182).*
   → Héberger le logo sur le site. Écrire « l'image du jeu ne quitte jamais votre PC ; seul le nom du PNJ est demandé à DofusDB ».

## Lore

10. **La recherche ne trouve pas les personnages.** Pour « Rathrosk » ou « Mériana », elle renvoie des quêtes, mais aucune fiche personnage. *Confirmé.*
    → Indexer les fiches et les lieux, et les mettre en tête des résultats.
11. **Le menu sur téléphone est coupé** : « Quêtes », « Chapitres » et « Voix des PNJ » sont hors de l'écran (543 px de menu pour 274 px visibles), sans indice. *Confirmé.*
    → Libellés courts ou bouton « Menu ».
12. **« Chapitres » ouvre le chapitre I, pas la liste.** *Confirmé (`href="#ch-2"`).*
    → Pointer vers le sommaire.
13. **Le filtre des quêtes garde l'ancienne recherche**, sans croix pour l'effacer : il reste 8 quêtes sur 182.
    → Ajouter une croix et « Voir toutes ».
14. **Carte des personnages** : noms minuscules (environ 8 px), fiche hors de vue après le clic, la molette zoome au lieu de défiler.
15. **« Écouter le chapitre »** : la barre de lecture s'affiche, puis la demande de 77 Mo la recouvre et cache le texte. Au clavier, cette demande ne prend pas le focus et Échap ne la ferme pas.
16. **Changement de chapitre** : le titre de l'onglet ne change pas, et le lecteur d'écran n'est pas prévenu.

## Plus petit (à faire en passant)

- Le lien « Aller au contenu » saute le panneau « En jeu ». Les titres dans les `<summary>` sortent du plan pour les lecteurs d'écran. Deux zones de texte de l'atelier n'ont pas d'étiquette.
- L'en-tête collant prend 17 % de l'écran sur téléphone, et plusieurs boutons font moins de 44 px.
- Du jargon reste sur la page des voix : onnxruntime, SHA-256, tesseract.js, Pocket TTS.
- 51 espaces ordinaires avant « : ; ! ? » au lieu d'espaces insécables, et une virgule manque à l'étape 2.
- La page des voix n'a pas d'aperçu Discord (og:image), alors que le lore en a un.
- Les fichiers `_headers` et `_redirects` ne sont pas appliqués par GitHub Pages.
- Le lore tutoie, la page des voix vouvoie ; le lore porte trois noms (« chemin », « lore », « livret »).
- Lore :
  - les flèches ← → changent de chapitre même quand on règle la vitesse au clavier ;
  - le bandeau de contact cache le bas du plan ;
  - le carnet cite un titre de chapitre faux.
- Firefox est cité pour la fenêtre flottante, qui n'existe que sur Chrome, Edge et Brave.

## Ce qui marche bien

- Les contrastes sont excellents : 15,4:1 pour le texte, 8,2:1 pour le texte secondaire.
- La page des voix est légère à l'ouverture (environ 50 Ko).
- Aucun défilement horizontal sur téléphone, texte de 17 px, focus clavier toujours visible.
- Le carnet de route suit le vrai parcours d'un joueur, à partir d'Astrub. La recherche est rapide et ignore les accents.
- La demande de téléchargement du lore est honnête : taille, une seule fois, mêmes voix que la page des voix.
- Le lore n'a aucun lien mort, et le balayage automatique des 42 chapitres n'a trouvé aucune faute évidente.

## Non revérifié

Ces constats viennent d'un seul testeur et sont tous mineurs :
- le choix d'une voix est peu clair ;
- les versions de Dofus prises en charge ne sont pas indiquées ;
- l'exemple n'affiche ni le texte lu ni la voix utilisée ;
- une fois, la carte du lore est restée vide au premier affichage (non reproduit).

Détail complet : `tts-server/cache/reprise/audit_*.json` (hors git).
