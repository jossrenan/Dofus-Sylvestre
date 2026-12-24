# Plan pour les voix v2 (à lancer plus tard)

Écrit le 23/12/2026, après six passes de prononciation et deux écoutes Whisper (300 puis 205 phrases).
Rien n'est lancé : c'est le plan à reprendre le jour où on améliore le modèle.

## Ce qu'on sait du modèle actuel (v1)

- Modèle Piper « medium » à 12 voix sur 16 places, affiné depuis siwis, arrêté à l'époque 61.
- Élèves de voix Pocket TTS : 9 lecteurs français CML, Javert, Estelle, et Charles (anglophone, VCTK).
- Corpus : ~572 phrases du lore + 66 répliques écrites, soit ~37 min par voix (Piper conseille au moins 1 h).
- Écoute du 23/12 : 0,954 en moyenne, mais 0,867 sur les répliques à tic et 0,91 sur les noms rares.
- Défauts qui ne viennent pas du texte (le dictionnaire n'y peut rien) :
  consonne + l (« bouclier » → « boucrier », Ecaflip perd son l 7/7, panoplie, clic, Claymore), b après nasale
  (« ombre » → « ondre »), interjections courtes, schwa de « ne », petits mots parfois avalés.
- Cause probable : un corpus de narration (le lore) trop court et sans dialogues, alors que le site lit des
  répliques de PNJ (questions, cris, tic, noms).

## Choix recommandé : reprendre le même modèle avec un nouveau corpus

Reprendre l'entraînement depuis le modèle v1 (époque 61), pas repartir de zéro :
- mêmes places et mêmes numéros de voix : la page n'a rien à changer, seul le fichier .onnx est remplacé ;
- quelques jours de calcul au lieu de deux semaines sur la RTX 3050 ;
- le modèle garde ce qu'il sait déjà (il est à 0,95 sur les phrases ordinaires).

Garde-fou : si, après ~30 époques sur le nouveau corpus, le banc d'écoute ne progresse pas sur les sons visés,
repartir de siwis avec tout le nouveau corpus (même nombre de places, mêmes numéros).

## Quatre nouvelles voix (décidé le 24/12/2026)

Charles (place 1) devient **fr-07**, Estelle (place 11) devient **fr-06**, et deux des quatre places libres prennent
**fr-19** (place 12, homme âgé, 63/63 sur les sons visés) et **fr-04** (place 13, femme jeune, 57/63). fr-08 est écartée
(51/63). Soit 14 voix sur 16 places (7 hommes, 7 femmes), 2 places encore libres ; le fichier du modèle ne grossit pas.
Coût : génération d'environ 84 h (14 voix × 6 h) au lieu de 72 h, et une époque d'environ 1 h 45 au lieu de 1 h 30
(corpus un sixième plus gros), soit 6 à 7 jours de PC au total. La page doit apprendre les deux voix des places 12 et 13
(fiche, sexe, registre, clarté) quand le modèle v2 est publié ; certains PNJ dont la voix est tirée parmi celles du
même sexe pourront changer de voix.

## Remplacer Charles et Estelle (décidé le 23/12/2026, revu le 24/12 ci-dessus)

Deux places du modèle v1 sont remplacées, en gardant leur numéro et leur sexe : la page ne change pas, seuls les
PNJ qui avaient ces voix en changent.

- **Charles** (homme, anglophone VCTK, léger accent) → **fr-07** : lecteur français CML, adulte, clarté 0,967,
  qualité estimée 3,31, sexe sûr (1,0). Autre choix : **fr-19** (homme âgé, 0,967), utile pour varier les âges
  (les 5 autres hommes sont tous adultes), mais qualité estimée plus basse (2,48).
- **Estelle** (femme, voix Kyutai, la moins claire du modèle : écartée de la page, d'où « 11 voix ») → **fr-08** :
  lectrice française CML, jeune, clarté 0,967, qualité 3,18. Son sexe est estimé avec moins de certitude (0,77) :
  l'écouter avant de lancer. Autres choix : **fr-06** (femme adulte, 0,937, 2,87) ou **fr-04** (femme jeune, 0,946).
- Avant la génération : écouter les candidates et candidats (Pocket TTS) et confirmer à l'oreille.
- Équilibre après remplacement : 6 hommes, 6 femmes, 12 voix utilisables, toutes françaises natives
  (Javert compris : don de voix Kyutai en français).
- Fichier du modèle inchangé (~77 Mo, 16 places dont 12 utilisées).

Sources des chiffres : tts-server/voix_auto.json (clarté mesurée par transcription, sexe et âge estimés).

Mesure du 24/12 sur les sons faibles (voir plus bas) : **fr-08 est la voix maître la plus faible** (51 sur 63 mots
visés entendus, contre 56 à 61 pour les 11 autres : « d'ambre » -> « dandre », « ombres » -> « ondres », « tremble »
-> « cremble », « panoplie » -> « panneau »). **fr-06** fait 59/63, **fr-04** 57/63. Côté hommes, **fr-19** fait 63/63
(il dit « panoplie » les deux fois), fr-07 58/63. Une seule prise par phrase : ±2 à 3 points de bruit, mais
l'écart de fr-08 est net. Proposition : fr-06 à la place 11, fr-07 ou fr-19 à la place 1, après écoute
(tts-server/cache/voix-v2-mesure/wav/<voix>/). Changer de voix ne coûte rien de plus (même script, `VOIX=…`).

## Le nouveau corpus (le cœur du travail)

Objectif : 1 h 30 à 2 h par voix, tirées de ce que le site lit vraiment.

1. **Passé par prononcer()** : chaque phrase est réécrite par le dictionnaire du site avant d'être lue par la voix
   maître et apprise. Le modèle apprend ainsi les graphies que la page lui enverra (Dofuss, Énutrof, hic…).
2. **Surtout des répliques du jeu** (corpus_tout.json, 51 000 mots distincts), choisies pour couvrir :
   - les sons faibles : groupes cl, bl, pl, gl, fl, cr, br, pr ; mb, mp, nb ; schwa ; « z » ;
   - les petits mots (les, aux, ses, est, ces, cet, toi, leur) dans des phrases rapides ;
   - le tic r→w, les mots étirés, les cris en capitales, les interjections (Râh, Ouâ, hic, Heum, Pfff…) ;
   - les questions, exclamations et phrases très courtes (prosodie de dialogue, absente du lore) ;
   - les noms du jeu, avec leur lecture décidée.
   Sélection gloutonne : prendre à chaque tour la réplique qui ajoute le plus de sons, de mots et de noms
   encore peu couverts, jusqu'à la durée visée.
3. **Garder une part du corpus v1** (le lore, ~30 %) pour que le modèle n'oublie pas la narration.
4. **Contrôle plus strict des enregistrements** : aujourd'hui une phrase passe si moins de 10 % des lettres
   diffèrent. Pour les phrases choisies pour un son faible, exiger que Whisper entende le mot visé (sinon la voix
   maître dit peut-être déjà « boucrier », et l'élève l'apprendrait). Mesurer d'abord la voix maître sur ces mots. Fait le 24/12 :
   voir « Mesure de la voix maître » et « Contrôle strict des enregistrements ».

## Mesure de la voix maître (24/12/2026, étape 4 faite)

`entrainement-voix/mesurer_maitre.py` : Pocket lit 51 phrases du corpus v2 choisies pour les sons faibles (2 par
groupe cl, bl, pl, gl, fl, cr, br, pr, mb/nb, mp ; Ecaflip, Claymore, Blanquette ; 2 phrases par interjection ;
petits mots, schwa de « ne », z), une prise par phrase, pour les 12 voix v2 et 3 candidates ; Whisper small transcrit
(comme le banc d'écoute). Un mot visé compte s'il est entendu avec son groupe écrit (`controle_v2.mot_entendu`).
Sorties hors dépôt : tts-server/cache/voix-v2-mesure/ (bilan.json, wav/ pour réécouter).

| voix | cl | bl | pl | gl | fl | cr | br | pr | mb/nb | mp | z | sons | schwa | petits mots |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| javert | 3/4 | 6/6 | 6/9 | 2/2 | 2/2 | 3/3 | 7/7 | 6/6 | 11/11 | 8/10 | 3/3 | 57/63 | 3/3 | 8/8 |
| fr-07 | 3/4 | 6/6 | 6/9 | 2/2 | 2/2 | 3/3 | 7/7 | 6/6 | 11/11 | 9/10 | 3/3 | 58/63 | 3/3 | 8/8 |
| fr-35 | 4/4 | 6/6 | 8/9 | 2/2 | 2/2 | 3/3 | 6/7 | 6/6 | 10/11 | 10/10 | 3/3 | 60/63 | 3/3 | 8/8 |
| fr-11 | 4/4 | 6/6 | 7/9 | 2/2 | 2/2 | 3/3 | 7/7 | 6/6 | 11/11 | 9/10 | 3/3 | 60/63 | 3/3 | 8/8 |
| fr-10 | 4/4 | 6/6 | 7/9 | 2/2 | 2/2 | 3/3 | 6/7 | 6/6 | 10/11 | 9/10 | 3/3 | 58/63 | 3/3 | 7/8 |
| fr-29 | 3/4 | 6/6 | 8/9 | 2/2 | 1/2 | 3/3 | 7/7 | 6/6 | 11/11 | 10/10 | 3/3 | 60/63 | 3/3 | 8/8 |
| fr-23 | 1/4 | 6/6 | 8/9 | 2/2 | 2/2 | 3/3 | 7/7 | 6/6 | 11/11 | 10/10 | 3/3 | 59/63 | 3/3 | 8/8 |
| fr-26 | 4/4 | 6/6 | 7/9 | 2/2 | 2/2 | 3/3 | 7/7 | 6/6 | 11/11 | 10/10 | 3/3 | 61/63 | 3/3 | 8/8 |
| fr-32 | 4/4 | 6/6 | 8/9 | 2/2 | 2/2 | 3/3 | 6/7 | 6/6 | 10/11 | 10/10 | 3/3 | 60/63 | 3/3 | 8/8 |
| fr-20 | 4/4 | 6/6 | 8/9 | 2/2 | 1/2 | 3/3 | 7/7 | 6/6 | 11/11 | 8/10 | 3/3 | 59/63 | 3/3 | 7/8 |
| fr-21 | 2/4 | 6/6 | 9/9 | 2/2 | 1/2 | 3/3 | 5/7 | 6/6 | 9/11 | 10/10 | 3/3 | 56/63 | 3/3 | 8/8 |
| fr-08 | 3/4 | 5/6 | 6/9 | 2/2 | 2/2 | 3/3 | 5/7 | 6/6 | 8/11 | 8/10 | 3/3 | 51/63 | 2/3 | 8/8 |
| fr-06 (candidate) | 3/4 | 6/6 | 7/9 | 2/2 | 2/2 | 3/3 | 7/7 | 6/6 | 11/11 | 9/10 | 3/3 | 59/63 | 3/3 | 8/8 |
| fr-04 (candidate) | 2/4 | 5/6 | 7/9 | 2/2 | 2/2 | 3/3 | 7/7 | 6/6 | 10/11 | 10/10 | 3/3 | 57/63 | 3/3 | 8/8 |
| fr-19 (candidat) | 4/4 | 6/6 | 9/9 | 2/2 | 2/2 | 3/3 | 7/7 | 6/6 | 11/11 | 10/10 | 3/3 | 63/63 | 3/3 | 8/8 |

Ce que la voix maître rate déjà (l'élève l'apprendrait sans le contrôle strict) :
- **« panoplie » -> « panopie »** (ou « panneau ») : 13 prises sur 24, 10 voix sur 12 (fr-20 et fr-21 le disent les
  deux fois, fr-19 aussi ; fr-06 et fr-04 jamais) ; c'est l'essentiel des ratés de « pl ». Le contrôle strict garde
  les prises justes (essai sur fr-08 : « Quelle panoplie ridicule » gardée à la 3e prise, « Quelle panoplie
  magnifique » rejetée après 3 prises).
- **« clairière » -> « carrière »** : 5 voix sur 12 (fr-07, fr-29, fr-23, fr-21, fr-08 ; et la candidate fr-04) ;
  « clé » -> « l'actuel », « crée » (javert, fr-23) ; « bouclier » -> « boucrier » (fr-23, fr-21).
- **mb/nb** : « ombres » -> « ondres » ou « hommes » (fr-35, fr-10, fr-08, fr-21), « d'ambre » -> « dandre » (fr-21,
  fr-08), « Sombre » -> « Sondre » (fr-32) : le défaut v1 « ombre » -> « ondre » vient en partie de la voix maître.
- **fl** : « reflet » -> « refait » (fr-29, fr-20, fr-21) ; **Ecaflip(us)** perd son l chez 10 voix sur 12
  (« Ecafipus ») : nom, pas contrôlé par mot (Whisper ne le connaît pas), seulement par lettres.
- cr, pr, gl, z : rien à signaler ; schwa : 1 raté (fr-08 « ne ») ; petits mots : 2 (fr-10 « les »,
  fr-20 « leur »).
- **Interjections** (2 phrases chacune, graphie du dictionnaire) : Pfeuh 3/24 (« Feu », « Peufeu » : Pocket ne sait
  pas dire « pf », aucune graphie essayée n'y arrive : Pff, Pfff, Peuh), Heum 6/24 (« Ham », « Homme », « M » ; lu
  « Hum », la graphie d'origine passe mieux : 4/6 contre 0/6 sur trois voix), Râh 9/24 et Ouâ 12/24 (Whisper écrit
  « Ah », « Wow » : peu fiable pour juger), hic 14/24 (« Ick », « ic » comptent comme bien dits).
- **Tic r -> w** : le texte réécrit pour espeak (« ouetououvé ») est lu aussi bien ou mieux que le tic du jeu
  (0,82 à 0,86 de lettres justes contre 0,78 à 0,85) : la voix maître lit le texte envoyé (`LIRE_TIC=envoye`).

## Contrôle strict des enregistrements (24/12/2026, étape 4 faite)

`entrainement-voix/generer_v2.py` + `controle_v2.py`. Une prise est gardée si :
1. au plus 10 % de lettres diffèrent de `corpus_v2_ref.txt` (interjections retirées des deux côtés ; lignes à tic :
   le meilleur des deux textes de référence) ;
2. **chaque mot choisi pour un son faible (cible `strict`, 2 448 dans le corpus) est entendu par Whisper avec son
   groupe écrit** : passage de 1 à 3 mots le plus proche, au plus ~1 lettre sur 4 de différence, et « cl », « mb »…
   écrit dedans ;
3. sa durée de parole ne dépasse pas 2,5 fois l'estimation (bafouillage).
Jusqu'à 3 prises ; la prise v1 du même texte est reprise si elle passe les mêmes contrôles (~200 lignes par voix).

Essais du 24/12 (hors dépôt : tts-server/cache/voix-v2-essai2/) :
- fr-08, 24 lignes prises au hasard dans le corpus : 21 gardées, 3 rejetées (lettres), 46 prises ;
- fr-29, 24 lignes dont 8 reprises de v1 : 20 gardées, 4 rejetées, 33 prises et 8 réécoutes de v1 ;
- fr-08, 12 lignes difficiles (bouclier, panoplie, clairière, ombres) : 7 gardées, 5 rejetées ; « Nous nous
  retrouverons dans la carrière de la forêt sombre » (4 % de lettres fausses : gardée par la règle v1) est rejetée
  3 fois par le mot visé, « Quelle panoplie ridicule » gardée à la 3e prise.
- Essayé et écarté : Whisper en int8 (torch) va 1,4 fois plus vite mais change 24 transcriptions sur 40, verdicts
  compris (« boucrier » devient « bouclier »).

## Mesurer avant de remplacer

- Relancer le banc d'écoute (tts-server/cache/banc-ecoute/, 400 phrases) et l'écoute de découverte
  (prono/nr5, nr6) sur le nouveau modèle, comparer à v1, voix par voix.
- Ne remplacer sur le site que si c'est mieux globalement ET sur les sons visés, sans voix qui régresse.
- Garder v1 (entrainement-voix/modeles/v1) pour revenir en arrière.

## Durées mesurées (24/12/2026, ce PC : i7-12700H, 16 Go, RTX 3050 portable 4 Go)

Génération (processeur seul, la carte graphique ne sert pas) :
- Whisper small, seul : 4,7 s par transcription (3 fils), 4,2 s (6 fils), 9 s (1 fil). Pocket : ~2,5 s par prise.
  Whisper est le goulot : il occupe tout le processeur, quel que soit le nombre de processus.
- 3 processus × 4 fils : 24 lignes en 245 s, soit ~5,3 s par écoute de Whisper pour tout le PC et ~10 s par ligne
  (1,9 prise par ligne en moyenne). 4 processus × 3 fils : 24 lignes en 234 s dont 8 reprises de v1, ~5,7 s par
  écoute : pas plus rapide, et 1,9 Go de mémoire par processus (4 × 1,9 Go dépasse ce qui est libre d'habitude).
- Par voix : ~1 950 lignes traitées pour 90 min gardées (15 % de rejets, ~1,95 prise par ligne, ~200 reprises de
  v1), soit ~3 700 écoutes × 5,5 à 6 s : **~6 h par voix**, **~72 h (3 jours et 3 nuits) pour les 12 voix**, PC
  allumé en continu. fr-08 parle vite (0,76 fois l'estimation) : elle traitera les 2 065 lignes (~6 h 30) et finira
  vers 75 min de parole, sous la cible.
- Le plan disait « ~7 h par voix sur 3 processus, 3 à 4 jours » : confirmé.

Entraînement (carte graphique) :
- v1 : 1 060 pas par époque à 0,51 pas/s (35 min) + validation et sauvegardes, ~55 min par époque.
- v2 : ~20 000 phrases (≈ 3 300 pas de 6), plus courtes (3,2 s contre 4,9 s), ~18 h d'audio contre ~9,6 h :
  **~1 h 30 par époque**, soit **~2 jours pour les 30 époques du garde-fou** et **~3 jours pour 50**.

Total : ~3 jours de génération puis 2 à 3 jours d'entraînement, soit **5 à 6 jours de PC allumé**, dont 2 à 3 jours
avec la carte graphique prise en continu. Pistes non essayées pour aller plus vite : Whisper sur la carte graphique
pendant la génération (`WHISPER=cuda` dans generer_v2.py, demande d'installer transformers et pocket-tts dans
l'environnement CUDA d'entraînement), ou moins de lignes par voix (`CIBLE_MIN=75`).
