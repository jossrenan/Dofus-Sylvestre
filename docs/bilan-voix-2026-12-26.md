# Bilan des voix (26/12/2026)

Six angles, chacun mesuré par un agent puis contre-vérifié par un autre : prononciation, texte envoyé à la voix,
banc d'écoute de la page, rendu audio, étiquettes v2, audio v2. 44 constats : 37 confirmés, 3 corrigés à la
vérification, 4 laissés à l'oreille. Les mesures passent par la chaîne exacte de la page
(toSentences, forSpeech, prononcer, piper-phonemize wasm, retoucherSons, modèle v1, resserrer, rognerBords).

## Corrigé sur la page et le lore

Prononciation (`prototype-ocr/voix/prononciation.js`) :

| Défaut | Fréquence | Correction |
|---|---|---|
| « moâ, toâ, avoâr » lus « mo-a, a-vo-ar » | 698 mots / 15 000 répliques | écrits « mwâ » (« Woâ » inchangé) |
| « rien » lu en deux syllabes [ʁiɛ̃] | 222 « rien » sur 636 | [ʁjɛ̃] dans retoucherSons |
| « confectionner, potion, situation » lus [tj] | 38 mots | « -cion » (son [sj]) |
| bruits sans voyelle épelés (« Sss », « Psst », « Crrk », « Shhh ») | ~300 mots | « Seuh », « Psitt », « Creuk », « Cheuh » |
| « Hmm », « Hm », « Mh » dits avec un h anglais | 72 répliques | « Heum », comme « Hum » |
| mots encore lus à l'anglaise après forSpeech (chant « Om », Boom, timer…) | 39 morceaux | « ôm », « Boum », « taillemeur »… |
| entrées du dictionnaire cassées par un e final (« Opene » [opn], « pratikere ») | 17 entrées | « Opène », « pratiké »… |
| noms japonais lus avec le u français (Kozaru, Pandawushu, Imaguni, Kuri…) | 23 noms, ~120 morceaux | u = « ou », comme Tanouki |
| « tous ceux » [tus], « le premier à » (liaison en r), « coulent » [kulɑ̃], « des fils du Grand Dragon » [fil], « amer » [ame] | 3 à 19 chacun | règles ou entrées ciblées |
| « <3 » lu « trois », « = » muet, « nº » épelé | lore (Dark Vlad) | « cœur », « égale », « numéro » |

Texte envoyé à la voix (`prototype-ocr/index.html`) :
- didascalies : la fin d'une didascalie sur plusieurs lignes était lue par la voix du PNJ (1 578 bulles sur 32 621
  messages simulés), le début de la réplique sautait après « *hoche la tête* » (704) ; après : 2 et 274, ces
  dernières n'étant que des mots étirés comptés à tort (« Haaa » → « Ha »). Les astérisques rendus en guillemets par
  l'OCR sont reconnus ;
- sigles à points (« S.L.I.P. », « U. S. Amakna ») : plus coupés en phrases d'une lettre (21 messages) ;
- phrases de plus de 220 caractères : coupées à la virgule ou devant « mais / et / où », plus au milieu d'un groupe
  (330 coupes sur 335 tombaient sur un espace quelconque).

Rendu audio (`prononciation.js`, page et lore) :
- consonne faible en début de phrase (« Fais », « Fuyez », « Remets ») : jusqu'à 120 ms de « f » coupés, 6,8 % des
  phrases perdaient au moins 30 ms ; gardée maintenant (vérifié dans le navigateur : ~100 ms de « f » avant la voyelle) ;
- fin des morceaux coupés par quickStart (« fleurisse » devenait « fleuri ») : 13 % des coupures perdaient au moins
  40 ms ; gardée en entier. Les ~0,55 s entre deux phrases ne changent pas ;
- coupes de resserrer : fondu de 5 ms (7 sauts au-dessus de -40 dB du pic, 0 après).

Choix des voix (`index.html`) :
- une fois les 13 voix de femme prises, toutes les femmes suivantes recevaient fr-29~grave : 46 % des PNJ sur cette
  voix, même voix pour deux femmes d'une conversation une fois sur deux (simulation sur le vrai code, 20 joueurs ×
  300 PNJ). Maintenant : jamais la voix de base d'un PNJ vu dans les 2 dernières minutes, puis la voix la moins prise ;
  la voix la plus prise tombe à 5 %, deux PNJ d'une conversation partagent une voix 2 fois sur 1 528 ;
- variantes sorties de la hauteur de leur sexe (fr-29~grave, fr-32~grave, fr-21~grave à ~170 Hz, fr-20~aigu à 148 Hz)
  retirées ;
- fr-21 de nouveau proposée (clarté 0,85 : 8,2 % de mots ratés au banc, mieux que fr-23 déjà proposée).

Contrôles : 0 mot lu à l'anglais sur les 8 634 mots du site ; sur 45 317 morceaux du jeu et du lore, 1 269 changent
de son, toutes les catégories relues, aucune régression ; page et lore testés dans le navigateur, sans erreur.

## Banc d'écoute de la page (référence v1)

`tts-server/cache/banc-page/` (hors dépôt, README) : 120 phrases (60 visées) × 11 voix, whisper-small 8 bits.
Mots ratés, à l'écrit / au son : fr-11 16,6 / 4,3 % ; fr-29 18,6 / 5,1 ; fr-32 18,1 / 6,2 ; fr-26 18,2 / 7,1 ;
fr-21 20,0 / 8,2 ; fr-35 19,1 / 8,8 ; fr-23 21,0 / 10,1 ; fr-10 23,4 / 10,2 ; fr-20 20,4 / 10,4 ; javert 22,4 / 11,5 ;
charles 29,1 / 17,8 ; ensemble 20,6 / 9,1 %.
- Défaut principal, dans le modèle et non la page : consonne + l. Au son, « cl » 30 %, « gl » 56 % (en partie
  Whisper), « fl » 52 %, « Ecaflip » 76 %, contre 8 % pour les autres mots. Les données v1 n'avaient ni « Ecaflip »,
  ni « flûte », ni « ongle ». Vitesse, bruit réduit ou « l » allongé n'y changent rien de mesurable.
- Bruit du modèle : un autre tirage déplace le total de plusieurs points. Pour juger la v2 : 120 phrases, 11 voix,
  deux graines, et un écart d'au moins 1,5 à 2 points.

## Données v2 (préparé ; rien n'est lancé, la génération continue)

- Corpus : 36 lignes dont le son change avec les corrections ci-dessus, pour les voix pas encore enregistrées
  (fr-10 et suivantes). Les lignes qui ne changent qu'à l'écrit gardent leur orthographe (Pocket lit le texte normal).
  `generer_v2.py` garde chaque version du corpus (`corpus_v2_versions/`) : une voix commencée continue sur la sienne.
- `nettoyer_v2.py` : copies nettoyées dans `donnees/groupe-v2-propre/` (pauses de Javert de 0,76 s ramenées à 0,38 s,
  souffle avant la parole chez fr-07 dans 25 % des prises effacé, attaques sans blanc complétées, volume par voix vers
  -19 dB, prises écrêtées écartées) et tri par les sons de la page : javert 1 490 → 1 553 prises, fr-07 1 649 → 1 733,
  fr-35 1 438 → 1 510.
- `sons_page_v2.js` et `entrainer_v2_sons_page.sh` : la v2 apprend les sons que la page envoie, sur l'audio nettoyé,
  toutes les voix ou aucune (sinon les places des voix absentes dériveraient). `assembler.py` arrête toujours
  l'ancienne voie. Durée estimée : ~2 h 30 par époque, 30 époques par défaut (~3 jours au lieu de 5 à 6 pour 50).

## À écouter ou à trancher

- Exemples avant/après : `tts-server/cache/exemples/bilan-rendu/` (débuts, coupures, variantes retirées, vitesse
  de Charles) et `tts-server/cache/exemples/v2-nettoyage/` (pauses, souffle, volume, 10 prises rattrapées).
- Liaison en z après « mais » (« mais‿il », 583 morceaux) : à comparer à l'oreille, comme les pauses.
- Pause de 650 ms à un « … » suivi d'une minuscule (« Nul ne peut s'en approcher… à moins de… », 7,9 % des
  messages) : peut-être trop longue, à comparer (350 ms ?).
- Virgule finale retirée au premier morceau des phrases coupées : effet non mesuré, test à faire.
- Débit de Charles (12 % plus rapide que la médiane) : à revoir avec la v2, où sa place est tenue par fr-07.
- Noms gardés tels quels faute d'usage connu : Dees (« Dise »), Koumiho, Ture Inge, Dixiens, Albuera.

## Corpus après la publication (26/12 matin)

- 40 lignes remises sur la page (noms décidés après le corpus, pluriels sans liaison en z, « Hess » au h anglais) ;
  trois gardent leur texte d'avant (1769, 1012, 1901). Contrôle de tout le corpus avec l'outil de sons de la page :
  2 234 lignes sur 2 236 donnent ses sons (les deux autres sont 1012 et 1901, gardées exprès).
- Lot « consonne + l » : 158 répliques du jeu ajoutées en fin de corpus (lignes 2079 à 2236), enregistrées en premier
  par les voix suivantes. Dans les 90 min : kl 164 → 234, ɡl 94 → 137, fl 101 → 171 occurrences, Ecaflip 11 → 14.
  Détail : `entrainement-voix/LISEZ-MOI.md`.
- Page (`prononciation.js`, à publier) : « Sidoas » redevient [sidoa] (pluriel de « Sidoa » : l'entrée « Sidoasse »
  faisait dire le s), « Hess » -> « Hèss » (h anglais), « Erf » -> « Erfe » (espeak lit « Erf » [ɛʁ], comme « nerf »).
- À voir (relecture du 26/12, page) : liaisons en z que la règle des pluriels ne couvre pas (« puis‿affronte »,
  « sept jours‿et », « tranchants‿et », « liés‿à ») ; « Oukine » (jeu) lu [ukin] et « Wukin » (lore) [wukin] pour la
  même dimension ; ligne 75 du corpus (« échoûent ») entendue « écous » ou « coups » par Whisper sur les 5 voix : à
  écouter, la voix maître dit peut-être [eku].

## Après la génération (~29/12)

1. Passe de complément (`LIGNES=…`, `SORTIE=…`) : lignes changées depuis la lecture des cinq premières voix (javert,
   fr-07, fr-35, fr-11 : 119 + 36 + 40 ; fr-10 : 40) et le lot 2079-2236 pour ces cinq voix. `sons_page_v2.js` devra
   lire ce dossier.
2. Écouter une trentaine de prises rattrapées avant d'adopter le tri (`decisions.tsv`).
3. `SONS_PAGE=1 A_BLANC=1`, puis l'entraînement ; banc à deux graines sur les sauvegardes des époques 5 à 30.
