# Corpus v2 des voix (23/12/2026, revu le soir même)

Première étape du plan `docs/plan-voix-v2.md` : le choix des phrases, en texte seulement. Rien n'a été lu par
Pocket TTS, rien n'a été entraîné.

## Refaire

    tts-server/.venv/Scripts/python.exe entrainement-voix/corpus_v2.py

Deux minutes environ (les sons espeak sont gardés dans `donnees/corpus_v2_phonemes.json`, hors dépôt). Le script lit
`index.html` (forSpeech, toSentences, splitSentences, et le retrait des didascalies de speakDialogue) et
`voix/prononciation.js` sans les modifier : à relancer si le dictionnaire ou la page changent avant la génération.
Dernier passage : après la 7e passe de prononciation (commit 02687d5) et le dernier index.html (21:32).

Depuis que la génération a commencé (24/12), **ne plus le relancer** : il réécrirait tout le corpus et décalerait les
numéros de ligne des enregistrements. Les changements se font ligne à ligne (25/12 : 114 lignes ; 26/12 : 36 puis 40
lignes remises sur la page) ou par ajout en fin de fichier (26/12 : lot « consonne + l », lignes 2079 à 2236,
enregistrées en premier) : voir `LISEZ-MOI.md`, « Corpus du 26/12 ».

Entrées :
- `tts-server/cache/reprise/corpus_tout.json` (répliques du jeu), `sources/site/content.json` (lore), `corpus.txt` (v1) ;
- `repliques_v2.txt` : 100 répliques écrites pour les interjections faibles (20 chacune : Râh, hic, Ouâ, Heum, Pfeuh),
  absentes du jeu en nombre utile et des bancs (écrites « Rah », « hips », « Waa »/« Wa », « Hum », « Pfff » : le
  dictionnaire et forSpeech les réécrivent comme sur le site).

Sorties :
- `corpus_v2.txt` : 2 065 phrases, une par ligne, **telles que la voix les recevra**. Lignes 1 à 1 678 : les 90 min
  visées (lore puis jeu) ; à partir de la ligne 1 679 (`reserve_premiere_ligne`) : la réserve (22,6 min, lore puis
  jeu), qui ne sert qu'à remplacer les prises rejetées. Chaque partie est dans l'ordre du choix (les plus utiles
  d'abord).
- `corpus_v2_ref.txt` : la même phrase sans le dictionnaire (forSpeech seul), **mots du tic remis en français**
  (« Tu seouas ouassasié » -> « Tu seras rassasié ») et voyelles doublées pour l'effet ramenées au mot : ce que
  Whisper doit écrire.
- `corpus_v2_couverture.json` : chiffres v1 / v2, étalonnage, phrases écartées, mots imposés, et pour chaque phrase
  les sons faibles avec `mot` (tel qu'envoyé, « Rattrosque »), `mot_ref` (tel que Whisper l'écrira, « Rathrosk ») et
  `strict` (vrai mot courant, ni nom, ni tic, ni réécrit : 2 448 cibles sur 4 477). `refs_avec_tic` donne pour 73
  lignes la référence avec le tic tel quel.
- hors dépôt, `donnees/corpus_v2_ecartees.json` : 40 exemples par motif d'écart, pour relire les filtres.

## Comment les phrases sont choisies

- **Découpe** : comme speakDialogue avec la narration ignorée (réglage par défaut) : didascalie au milieu d'une
  réplique retirée avant le découpage (« Holà moussaillon *hic* ! » -> « Holà moussaillon ! »), toSentences de la
  page, morceaux sans lettre ni chiffre jetés. Les didascalies à part sont gardées (lues avec la voix du narrateur),
  comptées à 60 %. La coupe de quickStart (premier morceau court pour démarrer vite) n'est pas reproduite : on
  apprend la phrase entière.
- **Candidates** : 86 769 phrases du jeu et les 104 écrites. Écartées : copies du site (628), restes de code, liens et
  sommaires (« … ch. »), gobelin chiffré ou à l'envers (aussi mot par mot : « en hpcfmjo »), charabia, mots épelés par
  espeak (« Hhh », « Mph », « FBA »), lettres répétées que la page ne ramène pas (« Sssi », « Ççça », « Mmmaître »),
  « un hic » (voir plus bas), moins de 8 lettres (« Hu… », « Gni ? »), fragments en minuscule de moins de 20 caractères.
- **Bancs d'écoute tenus à l'écart** : `banc-ecoute/corpus.json`, `prono/nr5`, `prono/nr6` (exemples « ex » compris)
  et les phrases écoutées des passes suivantes (`nr7/integ/ab7*.json`). Une phrase est écartée si elle est la même,
  contenue dans un texte du banc (titres du lore recollés sans ponctuation), si elle contient une phrase du banc, ou
  si elle est presque la même (difflib ≥ 0,85) : 1 347 répliques et 94 phrases du lore. Vérifié ensuite à part, par
  inclusion : aucune ligne de v2 ni de sa référence dans les bancs.
- **Plafonds** : tic r -> w 5 min ; « Moâ »/« Toâ » 8 phrases ; 10 phrases en tout pour le parler déformé
  (zézaiement, nez bouché, r -> l), le bégaiement, les virelangues (« Clic clac cloc… »), les mots inconnus et les
  listes de noms ; 2 phrases par gabarit (« X est la Méryde de Y. ») ; pas de presque-doublon d'une phrase déjà prise.
- **Sons faibles comptés mot par mot** : consonne + l/r et nasale + b/p seulement dans un vrai mot (français courant,
  nom du jeu vu au moins 3 fois ou nom du dictionnaire ; pas « rlyugluglu », « gliglis », « Humpf ») et seulement si
  le groupe est écrit dans le mot (« appeler », « Gobelin », « tomberas » n'en ont un que parce qu'espeak avale un e).
  Au plus 2 par phrase, et chaque mot porteur nouveau vaut plus qu'un exemple de plus d'un mot déjà vu. Groupes en fin
  de mot comptés à part (« sable », « règle », « cercle », « ombre »).
- **Mots imposés** : au moins 8 phrases (s'il en reste hors bancs) pour bouclier, panoplie, Ecaflip, clic, Claymore,
  ombre, cimetière, clairière, Blanquette, sable, règle, table, cercle, gloire, glace, tremble, pwince,
  notwe/êtwe/entwe, mewci, Ouabite (détail dans `mots_imposes`). Claymore n'a que 5 candidates, mewci 1, clic 5 hors
  virelangues.
- **Noms** : chaque nom vaut log(1 + phrases du jeu qui le portent) : Rattrosque, Mustam, Tanaténa passent avant les
  noms vus une fois.
- **Cris et mots étirés** ne sont plus visés : la page met les cris en minuscules et ramène les lettres étirées
  (« Ooh » -> « Oh »), le modèle ne les voit jamais.
- **Durée** : étalonnée sur l'audio v1 gardé (12 voix × ~590 phrases, R² 0,93) : 0,083 s par son + 0,40 s par pause,
  silences de début et de fin retirés. v1 = 48,2 min gardées pour la voix moyenne (51,1 min estimées pour les 638
  phrases avant le contrôle Whisper). v2 = 90,1 min (de 68 min pour Estelle à 101 min pour fr-29), ~103 min d'audio
  brut (×1,14 mesuré sur v1) ; 113 min avec la réserve.
- **Lore** : 30 % (27 min, 289 phrases, toutes de v1) ; un peu préféré quand le même texte a déjà un enregistrement v1
  contrôlé (~200 lignes par voix réutilisables, voir `audio_v1_reutilisable_par_voix`).

## v1 -> v2 (les 90 min, sans la réserve)

| | v1 (638 phrases) | v2 (1 678 phrases) |
|---|---|---|
| kl / bl / pl / gl / fl (occurrences) | 27 / 44 / 91 / 7 / 26 | 167 / 397 / 418 / 93 / 102 |
| … mots porteurs différents | 12 / 30 / 29 / 4 / 14 | 99 / 224 / 192 / 59 / 62 |
| kr / br / pr / tr / dr / gr / fr | 103 / 74 / 170 / 249 / 115 / 77 / 50 | 301 / 264 / 517 / 704 / 258 / 219 / 161 |
| ɑ̃b / ɑ̃p / ɔ̃b / ɔ̃p | 12 / 29 / 31 / 14 | 176 / 182 / 136 / 155 |
| ɛ̃b / ɛ̃p / œ̃b / œ̃p | 1 / 10 / 1 / 0 | 24 / 126 / 8 / 0 |
| schwa / z | 1 429 / 495 | 2 462 / 1 162 |
| les, aux, ses, est, ces, cet, toi, leur | 179, 18, 29, 59, 8, 1, 9, 15 | 380, 39, 41, 158, 52, 18, 28, 41 |
| Râh / hic / Ouâ / Heum / Pfeuh (phrases) | 0 / 0 / 0 / 0 / 0 | 20 / 20 / 24 / 22 / 21 |
| phrases avec interjection | 6 | 215 |
| tic r -> w | 0 | 66 phrases, 4,8 min (280 mots) |
| questions / exclamations / courtes (< 25 car.) | 3 % / 2 % / 0 % | 11 % / 16 % / 12 % |
| noms différents (dont lecture décidée) | 204 (51) | 882 (251) |
| part des occurrences de noms du jeu couverte | 27 % | 65 % |

œ̃p reste à 0 : le seul porteur était l'interjection « Humpf », plus comptée. ɛ̃b et œ̃b ont peu de mots en français
(imbécile, symbole, timbre ; humble).

## Ce qui a changé après la relecture (23/12 au soir)

Corrigé : sons faibles gonflés par le charabia et les virelangues (comptés par mot, plafonnés), fuites vers les bancs
(inclusion, clé « ex », nr7), référence du tic, phrases lues autrement par espeak et par la voix maître, cris et
étirés mesurés sur le texte brut, interjections faibles absentes (100 répliques écrites), noms fréquents oubliés,
découpe des didascalies de la nouvelle page, phrases trop courtes, tic trop présent (plafonné à 5 min), réserve,
réutilisation de l'audio v1, « :. », « un hic », gabarits, presque-doublons, e muet avalé par espeak.

Pas fait ici :
- « Moâ »/« Toâ » ne sont que plafonnés (8 phrases) : si la voix maître dit « mwa », la paire sons/audio reste
  propre à ce mot ;
- deux remarques pour le dictionnaire (pas touché ici) : « rah » en minuscules n'est pas réécrit « Râh » (l'entrée
  est sensible à la casse) ; « un hic » (le nom) reçoit la virgule du hoquet (« Il y a juste un, hic… ») : les 3
  répliques concernées sont écartées.

## Ce qui reste à faire

Mis à jour le 24/12/2026 : les étapes 1 et 2 sont faites (mesure et scripts), rien n'est lancé. Commandes :
`LISEZ-MOI.md`, « Modèle v2 : lancer » ; chiffres : `docs/plan-voix-v2.md`.

0. **Refaire ce corpus** avant la génération : `prononciation.js` et `index.html` ont changé le 24/12 (passe de
   prononciation en cours), après le dernier passage (23/12 21:39). Entrées vérifiées le 24/12 par lecture et par un
   essai de l'extraction de la page seule (sans écrire les sorties) : `corpus_tout.json`, `content.json`,
   `corpus.txt`, `repliques.txt`, `repliques_v2.txt`, les bancs (`banc-ecoute/corpus.json`, `prono/nr5`, `nr6`,
   `nr7…`) et `donnees/groupe/metadata.csv` sont là ; forSpeech, toSentences, splitSentences et le retrait des
   didascalies de speakDialogue sont toujours trouvés dans la page. Les sorties (`corpus_v2.txt`, `corpus_v2_ref.txt`,
   `corpus_v2_couverture.json` avec `cibles_par_phrase`, `refs_avec_tic`, `etalonnage`, `reserve_premiere_ligne`)
   sont celles que lisent `generer_v2.py` et `mesurer_maitre.py`.
1. ~~Mesurer la voix maître~~ : fait (`mesurer_maitre.py`, 12 voix + fr-06, fr-04, fr-19). Pocket rate déjà
   « panoplie » (13 prises sur 24), « clairière » (5 voix), « ombres »/« d'ambre » (mb), « reflet », Ecaflip(us) (10
   voix), Pfeuh et Heum ; le texte du tic réécrit pour espeak est mieux lu que le tic du jeu (on garde
   `LIRE_TIC=envoye`).
2. ~~Génération~~ : `generer_v2.py` fait tout ce qui était listé (référence et tic, mot visé pour les cibles `strict`,
   durée ≤ 2,5 fois l'estimation, reprise de l'audio v1, arrêt à 90 min, voix par numéro de place). Essayé sur 60
   lignes (fr-08, fr-29). ~6 h par voix sur 3 processus, ~3 jours pour 12 voix.
   - Option non retenue par défaut : `maitre_v2.json` (graphies pour la voix maître seule, par exemple
     `{"Heum": "Hum"}`, que Pocket dit mieux) : à décider ; « Pfeuh » ne passe avec aucune graphie.
3. **Entraînement** : reprise du modèle v1 publié (`version_1/last.ckpt`, export du 21/12 19:54), ~1 h 30 par
   époque, 30 époques avant le garde-fou (~2 jours), 50 au plus (~3 jours).
4. **Mesure** : banc d'écoute + nr5/nr6/nr7 sur le nouveau modèle, voix par voix ; remplacer v1 seulement si c'est
   mieux partout et sur les sons visés.
