# Étude : ce qui améliorerait les voix (25/12)

Quatre études (texte, modèle, v2, site) ont été relues et fusionnées. Les pistes en tête ont été revérifiées le 25/12 au soir sur le code et avec la chaîne de la page (node + piper-phonemize wasm, sans calcul lourd). Rien de ce qui a été corrigé aujourd'hui (th, -ee, 41 mots, plantage après ~120 phrases) n'est repris ici.

## Tableau

| Priorité | Piste | Gain pour l'auditeur | Effort | Quand | Certitude |
|---|---|---|---|---|---|
| 1 | Empêcher l'entraînement v2 de démarrer tout seul (**fait le 25/12**) | Évite 3-4 jours de GPU sur de mauvaises étiquettes | petit | avant le 28/12 | mesuré |
| 2 | Assembler la v2 avec les numéros de sons de la page | Le modèle apprend ce que la page lui enverra vraiment | moyen | avant entraînement v2 | mesuré |
| 3 | Dictionnaire : Uk'Not'Allag et Hell, plus un garde-fou (**fait le 25/12**) | Plus aucun nom lu à l'anglaise | petit | maintenant (site) | mesuré |
| 4 | Nettoyer l'audio v2 à l'assemblage (pauses, souffle, volume) | Pauses naturelles, plus de souffle avant les répliques, Javert à niveau | moyen | avant entraînement v2 | probable |
| 5 | Un seul banc d'écoute, fait avec la chaîne de la page | Décider v1/v2 sur ce que les visiteurs entendent | moyen | avant entraînement v2 (référence v1) | mesuré |
| 6 | Changer le nom du fichier du modèle v2 | Les visiteurs qui reviennent entendent bien la v2 | petit | à la publication v2 | mesuré |
| 7 | Lore : une vraie pause entre deux phrases d'un même morceau | Fin de phrase audible sur 1 morceau sur 10 | petit | maintenant (site) | mesuré |
| 8 | Réglages d'entraînement : validation, taux, sauvegardes | +8 % de phrases apprises, choix de la meilleure époque | petit | avant entraînement v2 | probable |
| 9 | Rattraper les prises rejetées à tort, écarter les fausses | +8 à 10 min d'audio utile par voix | petit | avant entraînement v2 | probable |
| 10 | Titres entre guillemets : une virgule avant et après | « quête » ne s'entend plus « qu'est » | petit | maintenant (site) | probable |
| 11 | Silences de tête et de fin, souffle avant la parole (page) | Réplique qui démarre ~0,2 s plus tôt, enchaînement plus serré | petit | maintenant (site) | mesuré |
| 12 | Lore : préparer 2 à 3 morceaux d'avance | Beaucoup moins de blancs pendant la lecture d'un chapitre | petit | maintenant (site) | probable |
| 13 | Vitesse et bruit par voix (length_scale, noise_w, noise_scale) | Voix rapides plus claires, Javert plus régulier | petit | après le banc (piste 5) | à vérifier |
| 14 | Paquet de sons : retirer 17 Mo de dictionnaires étrangers | Téléchargement 16 % plus léger | moyen | plus tard | mesuré |

## 1. Empêcher l'entraînement v2 de démarrer tout seul

**Constat.** `voix-v2.ps1` (Start-V2, ligne 53, et la relance automatique de la fenêtre « suivi ») lance `entrainer_groupe_v2.sh` sans `ETAPE`. Par défaut `ETAPE=tout` (ligne 18) : le script ne s'arrête après la génération que si `ETAPE=generation` (ligne 44). À la fin de la 14e voix, il enchaîne seul : `assembler.py` (ligne 58) reprend chaque metadata.csv tel quel, puis l'entraînement part avec `--data.espeak_voice fr` (ligne 70), c'est-à-dire l'espeak récent de Python, pas la chaîne du navigateur. Aucune décision du 25/12 n'est dans ce chemin. Rythme : fr-35 a pris 6 h 38 ; fr-11 a démarré à 19:30. Il reste ~10 voix, soit un départ automatique vers le 28/12.

**Fait le 25/12, sans pause.** Plutôt que de changer Start-V2 (il aurait fallu arrêter la génération), la garde est dans `assembler.py`, que le script relit au moment de la réunion : pour la v2, il écrit « === pause … entraînement retenu » dans `v2.log` et s'arrête (code 3), sauf `SONS_PAGE=1`. Le script s'arrête là (`set -e`), et la fenêtre « suivi » lit cette ligne comme une pause : elle ne relance rien. L'entraînement se lancera à la main, avec `SONS_PAGE=1`, une fois les sons de la page prêts (piste 2).

**Vérifier.** Dans `v2.log`, après la dernière voix, la ligne « === pause … entraînement retenu » et aucune ligne « Entraînement : … » ; le GPU reste libre.

## 2. Assembler la v2 avec les numéros de sons de la page

**Constat.** Vérifié ce soir avec la chaîne de la page : « Uk'Not'Allag » donne `ˈʌnətˌiːlaɡ`, « Hell » donne `hˈɛl`. Les étiquettes de la v1 portent la trace de l'autre outil : `runs/groupe/config.json` compte θ 482, ɹ 692, ɒ 373, ɪ 319, ð 54, ʌ 12, h 228, et ʲ 657 (jamais envoyé par la page). Trois pièges mesurés par les études :
- le texte de metadata.csv est déjà passé par `prononcer()` ; le repasser change 38 lignes sur 2 078 (Shukrute → Choukroute, Heimër → Aillemeur…) alors que Pocket a lu l'ancienne graphie ;
- les 114 lignes changées le 25/12 restent dans les voix déjà faites ;
- le cache de piper1-gpl nomme ses fichiers par numéro de ligne et 50 premières lettres (`train/vits/utils.py` lignes 59-67) : des sons changés pour un même texte ne seraient pas recalculés.

Bonne nouvelle : sur 4 332 morceaux du jeu, les deux outils ne diffèrent que par ʲ (255 cas). piper1-gpl accepte des numéros déjà faits (`dataset_type phoneme_ids`, `dataset.py` ligne 48).

**Proposition.** Un script node (base : `ids.js` du dossier d'étude) : pour chaque ligne gardée, le texte tel quel, **sans** `prononcer()`, puis wasm, `retoucherSons`, table `phoneme_id_map` (`^ _ … $`), module recréé toutes les 40 phrases comme la page. Sortie : `wav|voix|texte|numéros`. Écarter les lignes dont les sons contiennent ʌ ɪ θ ð ɹ ɒ iː ʲ ou h (sauf Heum), et les 114 lignes changées pour les voix enregistrées avec l'ancien corpus. Lancer avec `--data.dataset_type phoneme_ids` et un dossier de cache neuf.

**Vérifier.** Avant le lancement : 0 ligne changée par le script (pas de `prononcer()` en double), 0 son anglais, chaque son présent au moins 50 fois, 20 lignes tirées au hasard identiques aux numéros envoyés par la page.

## 3. Dictionnaire : Uk'Not'Allag et Hell, plus un garde-fou

**Constat.** L'entrée `"Not": "Notte"` (`voix/prononciation.js` ligne 6) s'applique avant le recollage des apostrophes (ligne 180) : « Uk'Not'Allag » devient « Uknotteallag », lu à l'anglaise. Le commentaire (ligne 13) voulait « Uknotallag ». « Hell » n'a aucune entrée (seul « Hellmut » en a une) : h anglais. Touchés : 31 répliques et 4 morceaux du lore pour Uk'Not'Allag, 18 répliques et ~12 morceaux pour Hell ; dans `corpus_v2.txt`, 2 lignes « Uknotteallag » et 6 lignes « Hell ». Sur le lore et 3 000 répliques, ce sont les seuls sons non français restants.

**Fait le 25/12.** « Uk'Not'Allag » → « Ouk-Notte-Allag », « Hell » → « Hèl », entrée « Not » retirée, « scott » → « squotte » : vérifié avec l'outil de la page. Garde-fou : `node sources/verifier_sons_anglais.js [fichiers]` (textes du site par défaut) liste tout mot lu en anglais par la chaîne de la page. Résultat : 0 sur les 8 634 mots du site ; sur les 36 230 mots du jeu, il ne reste que des onomatopées étirées, que forSpeech ramène avant la lecture. `corpus_v2.txt` refait avec ce dictionnaire (119 lignes changées au total ; les 4 voix commencées gardent l'ancien texte).

## 4. Nettoyer l'audio v2 à l'assemblage

**Constat.** Mesures des études sur 120 à 400 fichiers par voix : pause médiane dans les phrases de 0,78 s pour Javert, 0,52-0,55 s pour fr-29, fr-23, fr-26, contre 0,28 s pour fr-32. La page (`resserrer`, `prononciation.js` ~l.232) les ramène toutes à 0,3 s : rythme mécanique. Souffle d'inspiration ~0,2 s avant la parole dans 47 % des fichiers de fr-23, 37 % de fr-21, 25 % de fr-07 ; piper garde 0,25 s avant la parole (`dataset.py` ligne 73), donc il l'apprend. Volume : revérifié ce soir sur 30 fichiers, Javert à −24,2 dB, fr-07 −20,7, fr-35 −17,2. Écrêtage dans 3,8 % des fichiers de fr-21 et 2,9 % de fr-11.

**Proposition.** Dans l'assemblage (nouveau script, ou `assembler.py` qui n'est lu qu'à la fin de la génération) : copie nettoyée de chaque wav dans `donnees/groupe-v2/wav/` : pauses de plus de 0,45 s ramenées à ~0,35-0,40 s (coupe au milieu, fondu 10 ms) ; mise à zéro de ce qui précède la parole au-delà de 80 ms ; un gain par voix pour viser −19 dB, crête à 0,95 ; fichiers écrêtés atténués ou retirés.

**Vérifier.** Écouter 10 fichiers avant/après pour Javert, fr-23, fr-29. Après entraînement, compter sur le banc (piste 5) les coupes de `resserrer` et le souffle de tête : ils doivent baisser.

## 5. Un seul banc d'écoute, fait avec la chaîne de la page

**Constat.** Tous les bancs synthétisent avec `PiperVoice.synthesize_wav` (`banc-ecoute/ecoute.py` l.12, `ecoute_quant.py` l.14…) : espeak récent avec ʲ, sans `retoucherSons`, sans `resserrer` ni `egaliser`. Les chiffres du jour (10,8 % / 4,3 %) mesurent donc des sons que la page n'envoie pas. La clarté qui choisit les voix proposées (`clarte_navigateur.py`, 4 répliques) est bruitée : fr-21 écartée à 0,783 mais sa variante aiguë proposée à 0,89 ; Javert proposé alors qu'il est le plus faible des grands bancs (12,8 % contre 9,4 % pour fr-32). Les grands bancs ne couvrent que 3-4 voix. Les 51 phrases de `mesurer_maitre.py` viennent du corpus v2 : elles flatteraient la v2. Le banc de 400 phrases n'a aucune phrase du corpus v2 : bon témoin.

**Proposition.** Numéros de sons calculés une fois par node (comme `ids.js`), puis onnxruntime sur le processeur avec les mêmes réglages, `resserrer` et `egaliser`. Phrases : les 400 du banc + 60 phrases visées (cl, bl, mb, Ecaflip, panoplie, tic…) prises hors `corpus_v2_ref.txt`. Les 14 voix. Mesurer v1 maintenant comme référence (après la génération, processeur libre). Règle écrite d'avance pour publier v2 : taux au son en baisse d'au moins 0,5 point au total, sons visés en progrès, aucune voix qui recule de plus de 2 points, plus 20 paires écoutées à l'aveugle. Y comparer 3 époques exportées (last, meilleure val_mos, meilleure val_mel) plutôt que last seul, et vérifier que chaque voix garde sa hauteur et son sexe (risque « tout Pocket »). Régénérer ensuite `WEB_VOICES` et `WEB_CLARTE_SHIFT` à partir de ce banc.

**Vérifier.** Le banc v1 refait deux fois donne des chiffres à ±0,5 point près ; sinon ajouter des phrases.

## 6. Changer le nom du fichier du modèle v2

**Constat.** `webBytes` (`index.html` l.1852-1856) et `bytes` (`moteur.js` l.20-24) renvoient le fichier gardé dans « piper-voix-v2 » sans contrôler son empreinte. `plan-voix-v2.md` l.20 prévoit que « seul le fichier .onnx est remplacé ». À la même adresse, quiconque a déjà téléchargé les voix garderait la v1, sans message.

**Proposition.** Nom versionné (`fr_FR-sylvestre_groupe-v2-medium.onnx` et `.onnx.json`) dans `WEB_MODELS` et `BASE` de moteur.js, avec les empreintes ; supprimer l'ancienne entrée au chargement (comme l.1845 pour v1) ; afficher « Nouvelles voix disponibles (77 Mo) » à qui n'a que l'ancien. Mettre à jour les fiches des places 1, 11, 12, 13.

**Vérifier.** Sur un navigateur qui a la v1 en stockage, la page propose la v2 et le stockage ne contient plus qu'un modèle.

## 7. Lore : une vraie pause entre deux phrases d'un même morceau

**Constat.** `decouper()` réunit les phrases jusqu'à 160 caractères, puis `ids()` (`moteur.js` l.100) aplatit tout en un seul `^…$`. Vérifié ce soir : « C'est fini. Je pars. » donne `sɛ finˈi.ʒə- pˈaʁ` : le point collé au mot suivant. À l'entraînement, chaque phrase a son `$ ^`. 221 morceaux du lore sur 2 068 (10,7 %) ont plusieurs phrases ; blanc mesuré entre elles 0,08-0,14 s collées, contre 0,47-1,05 s séparées. La page des voix n'est pas touchée (elle coupe en phrases).

**Proposition.** Dans `dire()`, synthétiser chaque phrase à part et coller les sons avec ~0,3 s de blanc ; garder le regroupement à 160 caractères pour l'affichage.

**Vérifier.** Sur 3 morceaux à deux phrases, un blanc d'au moins 0,25 s entre les phrases, et une intonation de fin à l'oreille.

## 8. Réglages d'entraînement

**Constat.** `validation_split` vaut 0,1 (`dataset.py` l.65) : ~2 100 phrases v2 jamais apprises, phrases visées comprises. Le départ warmstart repart à 2e-4 alors que la v1 a fini à ~1e-5. Seuls last, pause et les meilleurs val_mos/val_mel sont gardés ; val_mos (14 phrases) varie de 2,95 à 3,10 sur les dernières époques v1 : du bruit. Les époques v1 sont passées de ~40 à ~52 min en cours de route : compter ~2 h par époque v2.

**Proposition.** `--data.validation_split 0.02`, `LR=1e-4` (variable déjà prévue), une sauvegarde toutes les 5 époques (924 Mo chacune). Choisir l'arrêt au banc (piste 5), jamais sur val_mos.

**Vérifier.** Banc rapide (60 phrases visées × 14 voix, ~1 h de processeur) aux époques 5, 10, 20 : la v2 ne recule pas sur les phrases ordinaires.

## 9. Rattraper les prises rejetées à tort, écarter les fausses

**Constat.** Rejets : Javert 22 %, fr-07 20,6 % (corpus épuisé à 88,9 min), fr-35 18,8 %, contre 15 % prévus. 97 % viennent de la règle des lettres (orthographe contre Whisper) : « Puiske » / « Puisque » est rejeté alors que le son est juste. Rejugés par les sons depuis `rejets.tsv` : 156 à 194 prises par voix passent sous 8 % de sons faux (~9-10 min). À l'inverse, ~5 % des prises gardées ont plus de 15 % de sons faux.

**Proposition.** À l'assemblage, sans Pocket ni Whisper : accepter une prise rejetée à ≤ 8 % de sons faux (sons faits par la chaîne de la page, pas par l'espeak Python qui fausse « th »), écarter une prise gardée à > 15 % ou dont un nom visé a perdu son groupe (Ecaflip sans l).

**Vérifier.** Écouter 30 prises rattrapées au hasard avant d'adopter la règle.

## 10. Titres entre guillemets

**Constat.** Les guillemets ne donnent aucun son : « quête « Une ombre au tableau » » devient `kˈɛt yn ˈɔ̃bʁ o tablˈo` (vérifié ce soir). « quête » est le mot courant le plus raté des bancs : 29 fois sur 75 (« qu'est », « qu'être »). 76 morceaux du lore ont un titre après « quête », 17 après « livre » ; 22 lignes du corpus v2.

**Proposition.** Dans `prononcer()`, après quête(s), livre, succès, chapitre, titre : une virgule avant et après le titre. Pas pour tous les guillemets.

**Vérifier.** Les 75 phrases du banc qui contiennent « quête » : le taux de ratés doit baisser nettement. Non mesuré à ce jour.

## 11. Silences de tête et de fin, souffle avant la parole (page)

**Constat.** Chaque phrase commence par 210-260 ms de silence et finit par 210-320 ms (10 phrases, fr-32 et Javert). `resserrer` ne touche ni la tête ni la fin ; `rognerBords` (`index.html` l.1451) ne sert qu'aux coupes de quickStart. Le souffle appris par fr-23 et fr-21 reste donc entendu en tête de réplique (refait sur 1 phrase de test sur 3 pour fr-23).

**Proposition.** Dans `synthWeb` et `dire()`, après `resserrer` : tête à 0 ms pour la première phrase d'une bulle, 30 ms ensuite ; zéro (fondu 10 ms) sur ce qui précède la parole au-delà de 60-80 ms ; fin selon la ponctuation (~250 ms après « . », 300 après « ? ! », 450 après « … »). Une fonction partagée dans `prononciation.js`.

**Vérifier.** Sur 10 répliques, premier son ~0,2 s plus tôt, plus de souffle en tête chez fr-23.

## 12. Lore : préparer 2 à 3 morceaux d'avance

**Constat.** `lire()` (`Site_lore_Dofus_Sylvestre.html` l.931-941) ne prépare que le morceau suivant. Simulation sur les 44 chapitres (2 057 morceaux, 1 fil, 0,45 s de calcul par seconde de son) : 381 blancs, 771 s de silence ; 3 d'avance : 20 blancs, 31 s. Pas de « chauffe » dans `moteur.js`, alors que la page des voix en a une.

**Proposition.** Enchaîner i+1, i+2, i+3 l'un après l'autre (jamais en parallèle), une phrase de chauffe dans `prepare()`, premier morceau coupé à une virgule comme quickStart.

**Vérifier.** Chronométrer un chapitre long dans Chrome : nombre de blancs de plus de 1 s. C'est une simulation, pas une mesure en navigateur.

## 13. Vitesse et bruit par voix

**Constat.** Toutes les voix ont les mêmes réglages (length_scale 1, noise_scale 0,667, noise_w 0,8). Sur les mêmes phrases, Estelle parle en 6,19 s, Charles 7,80, fr-10 8,06, les autres 9,3-10,1 ; la voix la plus rapide est la moins claire. Les remplaçantes v2 fr-06 (21,7 car./s) et fr-07 (20,1) sont les plus rapides des 14. Javert dure 10,13 puis 8,91 s sur les mêmes phrases (noise_w).

**Proposition.** Un champ « vitesse » (et au besoin « bruit ») par fiche `WEB_VOICES`, multiplié aux réglages. Valeurs à tester au banc : Charles/fr-07 1,10-1,15, fr-10 1,10, fr-21 1,08 ; noise_w 0,6 pour Javert.

**Vérifier.** Uniquement au banc (piste 5) : garder une valeur si le taux au son baisse sans que la voix sonne plate. Rien n'est mesuré sur la clarté à ce jour.

## 14. Paquet de sons : 17 Mo de dictionnaires étrangers

**Constat.** `lib/piper/piper_phonemize.data` pèse 18 Mo, dont 17,26 Mo de dictionnaires d'autres langues ; le français n'utilise que `fr_dict` (64 Ko), les fichiers communs et `en_dict`. Ce fichier et `ort-wasm-simd-threaded.wasm` (11,2 Mo) ne sont pas dans le stockage des voix. Total réel ~106 Mo, le site annonce ~85 Mo (`index.html` l.246).

**Proposition.** Refaire le paquet avec seulement les fichiers utiles, après la v2.

**Vérifier.** Sons identiques octet pour octet sur 15 000 textes entre l'ancien et le nouveau paquet. Sinon, ne pas publier : la v2 est entraînée sur cette chaîne. En attendant, corriger le chiffre affiché.

## Ce qu'il ne faut pas faire

- **Laisser l'entraînement partir avec `--data.espeak_voice fr`** : il referait les sons avec l'autre outil (ʲ, sons anglais) et perdrait l'intérêt de la v2.
- **Repasser `prononcer()` sur metadata.csv** : 38 lignes changeraient alors que l'audio suit l'ancien texte.
- **Réutiliser l'ancien dossier de cache d'entraînement** : il reprendrait en silence d'anciens sons.
- **Modifier `entrainer_groupe_v2.sh` pendant qu'il tourne** : bash le lit au fil de l'eau.
- **Remplacer le .onnx à la même adresse** : les visiteurs qui reviennent garderaient la v1.
- **Juger la v2 sur les 51 phrases de `mesurer_maitre.py` ou avec `PiperVoice` en Python** : phrases du corpus, et pas la chaîne de la page.
- **Choisir l'époque sur val_mos seul** : 14 phrases, écart de bruit plus grand que l'écart entre époques.
- **Une virgule autour de tous les guillemets** : « le « dragon aux mille couleurs » » doit rester d'un souffle.
- **Modèle allégé (8 bits)** : écarté par décision, sauf s'il est meilleur au banc.
- **Pistes écartées pour l'instant** :
  - virgule finale des morceaux de quickStart (20 % des débuts) : aucun écart mesuré sur 9 essais, à écouter seulement si le temps le permet ;
  - lecture par Web Audio à la place des éléments Audio : gros changement, gain non mesuré ;
  - lecteur unique et commandes d'écran verrouillé sur téléphone : utile mais non testé sur iPhone, à faire après la v2 ;
  - modèle « déjà optimisé » pour une préparation plus rapide : mesuré en natif seulement (1,84 s → 0,58 s de création), à vérifier dans Chrome avec le fichier v2 ;
  - calcul sur plusieurs cœurs (service worker COOP/COEP) : 2,3 fois plus rapide en natif, mais risque de casser les images DofusDB sur Safari ; à tester dans une branche, plus tard.
