# Banc des bulles

Comme le banc d'écoute pour les voix : on mesure le repérage des bulles **avant** de le changer, puis on compare.
Le banc passe chaque image dans la page des voix telle qu'elle est (son code n'est pas modifié) et note :
bulle repérée (et son cadre), bandeau du nom repéré, nom lu, texte lu, texte exact trouvé chez DofusDB,
texte final qui serait dit, temps.

Ce dossier ne contient que les scripts (suivis par git). Les images et les résultats vont dans
`tts-server/cache/banc-bulles/`, ignoré par git : **aucune image du jeu dans git**. `outils/` n'est pas publié
(le site en ligne est fait par `sources/build_netlify.py`, qui ne copie que des fichiers nommés).

## Les dossiers d'images

Chaque dossier sous `tts-server/cache/banc-bulles/` qui a un `attendu.json` est passé au banc :

```json
{ "ma-capture.png": { "texte": "Texte exact de la bulle, tel qu'affiché.", "pnj": "Nom du PNJ" } }
```

Champs facultatifs : `"bulle": false` (image sans bulle de PNJ, qui ne doit rien faire dire : infobulle, écran vide),
`"boite": { "x", "y", "w", "h" }` (cadre de la bulle en pixels, pour vérifier le cadre trouvé), `"note"`.
`texte` vide : seuls le repérage et le nom sont mesurés. `pnj` vide ou « — » : le nom n'est pas mesuré.

- `synthetiques/` : 20 fausses fenêtres Dofus **dessinées** (et 2 sans bulle), avec de vraies répliques de PNJ.
  Refaites à l'identique par `node outils/banc-bulles/fabriquer.mjs`. Elles suivent la forme de bulle que la page
  suppose (bleu nuit ou gris, bandeau parchemin au-dessus du bord) : elles vérifient les variations (position,
  1 à 4 lignes, fond clair ou sombre, 720p, 1080p, 1440p, taille d'interface, JPEG réduit), pas le vrai jeu.
- `captures/` : **tes vraies captures**. Dans Dofus, fais une capture de la fenêtre du jeu avec une bulle ouverte
  (Windows : Alt + Impr. écran, puis colle dans Paint et enregistre en PNG ; ou le bouton « Bulle non lue » de la
  page, qui enregistre l'image dans tes téléchargements). Mets le PNG dans `captures/` et ajoute son entrée dans
  `captures/attendu.json` en recopiant le texte exact de la bulle et le nom du PNJ.
- `joueurs/` : les images des signalements « Bulle non lue » envoyés par les joueurs. Le tri des retours
  (`outils/retours/trier.mjs`) les y range et ajoute leur entrée dans `joueurs/attendu.json`, avec le PNJ indiqué
  par le joueur et `texte` vide : complète `texte` d'après l'image (le tri ne le réécrit jamais). Ces images sont
  réduites (1280 px de large au plus, JPEG) et peuvent montrer le pseudo ou le chat du joueur : ne les publie pas.

## Lancer le banc

Depuis la racine du dépôt :

```
node outils/banc-bulles/banc.mjs
```

La page `prototype-ocr/` est servie sur `127.0.0.2` (elle s'y croit en ligne) et ouverte dans un Chrome sans
fenêtre, arrêté à la fin. Chaque image est chargée par « Charger une capture » (outils de test), puis montrée à la
surveillance comme si c'était la fenêtre Dofus partagée : aucun vrai partage d'écran. La voix est coupée. La page
interroge DofusDB comme d'habitude (deux requêtes par PNJ, gardées en mémoire).

Options :
- `--site <dossier>` : passer le banc sur le site construit, comme en ligne. Pour le construire sans rien toucher
  d'autre : `python outils/banc-bulles/construire.py <dossier>` (par exemple sous `tts-server/cache/banc-bulles/site`).
- `--sans-dofusdb` : comme hors connexion (le texte dit est celui de l'OCR).
- `--dossiers captures,joueurs` : seulement ces dossiers.
- `--nom avant-correctif` : étiquette ajoutée au nom du fichier de résultats.

Résultats : `tts-server/cache/banc-bulles/resultats/resultats-AAAA-MM-JJ[-étiquette].md` (tableau) et `.json`.
L'erreur caractères compare le texte lu (après nettoyage, avant DofusDB) au texte attendu ; « texte final exact »
compare ce qui serait dit (texte de DofusDB s'il est trouvé, sinon celui de l'OCR).

## Comparer avant et après un changement

```
node outils/banc-bulles/banc.mjs --nom avant
(changer le repérage dans prototype-ocr/index.html)
node outils/banc-bulles/banc.mjs --nom apres
node outils/banc-bulles/comparer.mjs resultats-AAAA-MM-JJ-avant resultats-AAAA-MM-JJ-apres
```

La comparaison donne les mesures côte à côte, puis la liste des images qui vont mieux et de celles qui vont
moins bien. Un changement ne passe que s'il n'abîme aucune vraie capture.
