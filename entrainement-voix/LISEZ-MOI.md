# Entraîner nos propres voix (mode « sans installation »)

But : donner au mode navigateur des voix plus naturelles, sans rien installer chez les joueurs.
On « distille » une bonne voix de Pocket TTS (trop lourd pour un navigateur) dans un petit modèle
Piper (63 Mo, lu dans la page par onnxruntime-web comme les autres voix Piper).

## Étapes

1. **Corpus** : `corpus.py` extrait ~570 phrases du livret (notre texte, plein de noms du lore) ;
   `repliques.txt` ajoute 66 répliques de PNJ écrites pour l'occasion (questions, exclamations).
2. **Enregistrement** : `generer.py <voix> [part nparts]` fait lire chaque phrase par Pocket TTS,
   puis la fait retranscrire par Whisper small. Une phrase n'est gardée que si moins de 10 % des
   lettres diffèrent (mesure par lettre : Whisper écrit mal « Hélioboros » mais l'entend ; un mot
   avalé, lui, est rejeté). Trois essais par phrase, le meilleur est gardé. Sortie dans
   `donnees/<voix>/` (hors dépôt) : `wav/`, `metadata.csv`, `erreurs.tsv`, `rejets/`.
3. **Entraînement** : `entrainer.sh <voix> <époques>` attend la fin du corpus, affine le
   checkpoint français Piper « siwis medium » (rhasspy/piper-checkpoints, CC BY 4.0) sur la
   carte graphique, exporte le modèle ONNX dans `modeles/`, puis mesure sa clarté
   (`tts-server/clarte_navigateur.py`, même règle de 0,80 que les autres voix).

## Environnement d'entraînement (hors dépôt)

Dans un dossier à part (`W`, par défaut `Documents/voix-entrainement`) : Python 3.12, PyTorch CUDA,
`piper-tts` 1.9.2 et ses dépendances d'entraînement, le dossier `train` du dépôt
OHF-voice/piper1-gpl copié dans `piper_tts`, et `monotonic_align` compilé avec Cython et MSVC.
Testé sur une RTX 3050 portable (4 Go) : lots de 12, environ une seconde par pas.

## Voix choisies et licences

- **Estelle** (pilote) : voix française de Pocket TTS, enregistrement de Kyutai publié en CC0.
  Pas de clonage d'une personne réelle sans accord : seules des voix publiées sous licence libre
  par leurs auteurs sont utilisées.
- Modèle obtenu : affiné depuis Piper siwis (CC BY 4.0, SIWIS) ; audio produit par Pocket TTS
  (Kyutai, modèle CC BY 4.0). À citer avec la voix.

## Résultat : Estelle (17 décembre 2026)

- Corpus : 572 phrases gardées sur 638 (37 min d'audio), environ 3 h de génération sur deux processus.
- Entraînement : 250 passages, environ 24 h sur une RTX 3050 portable de 4 Go. Les lots de 12 débordaient
  de la mémoire de la carte (6 min par passage) ; en lots de 6, environ 3 min 30.
- Clarté (moyenne de 3 mesures, la mesure seule varie de ±0,05) : 0,832 normale, 0,819 grave, 0,767 aiguë.
  Normale et grave sont dans la page (`prototype-ocr/voix/`, 63 Mo, servie par Netlify avec la page) ;
  l'aiguë est écartée. Fiche : `prototype-ocr/voix/MODEL_CARD.md`.
- La voix d'origine (Pocket) a une clarté de 0,921 : l'élève reste en dessous. Piste pour faire mieux :
  un corpus 2 à 3 fois plus grand (la documentation de Piper conseille au moins une heure).

## Modèle à plusieurs voix (lancé le 17 décembre 2026)

Un seul modèle Piper pour 11 voix de Pocket sous licence libre, plus Estelle (ajoutée le 18 décembre), plutôt
qu'un modèle par voix : environ 77 Mo au lieu de 12 × 63 Mo à télécharger dans le navigateur.

- Voix (6 hommes, 6 femmes) : Javert (CC0, dons de voix Kyutai) ; Charles (CC BY 4.0, enregistrement VCTK,
  Centre for Speech Technology Research, université d'Édimbourg ; anglophone, léger accent possible) ;
  fr-35, fr-11, fr-10, fr-29, fr-23, fr-26, fr-32, fr-20, fr-21 (lecteurs français natifs du jeu de données
  CML-TTS, CC BY 4.0, via kyutai/tts-voices ; demandent le modèle Pocket avec clonage, donc la connexion
  Hugging Face) ; Estelle en dernier.
- Choix du 18 décembre : les 35 voix CML mesurées (`clarte_auto.py fr-`) ont de 0,86 à 0,967 de clarté, 21 au-dessus
  de 0,93 ; les 7 voix VCTK pas encore générées (Paul, Jane, Mary, Eve, Azelma, Anna, Vera : 0,83 à 0,90) ont
  été remplacées par les meilleures voix françaises, en équilibrant hommes et femmes (sexe estimé par
  `notes_auto.py`). Le début du corpus de Paul (donnees/paul) n'est pas utilisé. Puis Michael (0,887) et
  Eponine (0,875), déjà générées mais avec seulement 175 phrases gardées chacune, remplacées par fr-20 (0,967)
  et fr-21 (0,948) ; leurs corpus restent dans donnees/ sans servir.
- Lancer (reprend là où il s'est arrêté, à tout moment) : `bash entrainement-voix/entrainer_groupe.sh`
  1. `generer.py` lit le corpus avec chaque voix (3 processus, ~2 h 30 par voix), Whisper vérifie ;
  2. `assembler.py` réunit les corpus (lignes `voix/wav/fichier|voix|texte`), Estelle en dernier (`AJOUT`) ;
  3. entraînement à 12 voix sur 16 places depuis siwis (`--model.num_speakers 16`, `--model.warmstart_ckpt`) : Piper part du
     modèle de base pour toutes les voix (conditionnement des voix mis à zéro), 60 époques, batch 6 ;
  4. export ONNX dans `modeles/`.
- Mesure : `tts-server/clarte_navigateur.py "nom=modele.onnx#3"` pour la voix 3 du modèle.
- Essai validé avant le lancement : 2 voix, 13 phrases, 2 époques ; export et lecture de chaque voix corrects.
- Ajouter une voix plus tard (4 places libres) : faire son corpus, la mettre en fin de liste
  (`AJOUT="estelle nouvelle"`, les numéros suivent l'ordre d'apparition, ceux des voix existantes ne bougent pas)
  et relancer avec plus d'époques (`EPOCHS=75`) : l'entraînement repart du modèle fini, pas de zéro.
  Le nombre de places est figé à la création ; au-delà de 16, il faudrait tout réentraîner.
  Essai validé le 18 décembre : 2 voix sur 4 places, puis une 3ᵉ ajoutée par reprise ; numéros conservés.
- Autres bonnes voix françaises pour les places libres : fr-07, fr-08, fr-19, fr-30 (0,967), fr-24,
  fr-28, fr-15 (0,957).
