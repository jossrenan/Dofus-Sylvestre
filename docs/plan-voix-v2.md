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

## Remplacer Charles et Estelle (décidé le 23/12/2026)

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
   maître dit peut-être déjà « boucrier », et l'élève l'apprendrait). Mesurer d'abord la voix maître sur ces mots.

## Mesurer avant de remplacer

- Relancer le banc d'écoute (tts-server/cache/banc-ecoute/, 400 phrases) et l'écoute de découverte
  (prono/nr5, nr6) sur le nouveau modèle, comparer à v1, voix par voix.
- Ne remplacer sur le site que si c'est mieux globalement ET sur les sons visés, sans voix qui régresse.
- Garder v1 (entrainement-voix/modeles/v1) pour revenir en arrière.

## Ordre de grandeur

- Génération : ~3 fois le corpus actuel, soit environ 7 h par voix sur 3 processus, ~3 à 4 jours pour 12 voix.
- Entraînement : ~40 à 60 époques de plus, quelques jours sur la RTX 3050 (lots de 6).
- Taille du fichier inchangée (~77 Mo), même vitesse dans le navigateur.
