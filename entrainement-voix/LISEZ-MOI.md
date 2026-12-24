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

## Modèle v2 : lancer (prêt le 24/12/2026, rien n'est lancé)

Plan et chiffres mesurés : `docs/plan-voix-v2.md` ; corpus : `corpus_v2.md`. Mêmes 16 places, mêmes numéros :
Charles (place 1) devient fr-07, Estelle (place 11) devient fr-06, et fr-19 et fr-04 prennent les places 12 et 13
(décidé le 24/12 ; fr-08 écartée ; ou les voix choisies à leur place, voir
« Avant de lancer »). Toutes les commandes se tapent dans Git Bash, depuis la racine du projet.

Fichiers :
- `generer_v2.py` : enregistrements d'une voix (Pocket lit `corpus_v2.txt`, Whisper small vérifie avec le contrôle
  strict : un mot choisi pour un son faible doit être entendu avec son groupe écrit), sortie `donnees/v2/<voix>/` ;
- `controle_v2.py` : ce que Whisper doit entendre (lettres, mot visé, interjections) ;
- `entrainer_groupe_v2.sh` : toutes les voix, réunion, entraînement repris du modèle v1, export dans `modeles/v2/` ;
- `mesurer_maitre.py` : mesure de la voix maître sur les sons faibles (faite le 24/12, résultats dans le plan).

### Avant de lancer

1. Refaire le corpus si le dictionnaire ou la page ont changé depuis le 23/12 21:39 (c'est le cas :
   `prononciation.js` et `index.html` du 24/12) :
   `tts-server/.venv/Scripts/python.exe entrainement-voix/corpus_v2.py`. Les enregistrements sont nommés par numéro
   de ligne : `generer_v2.py` refuse de continuer dans un dossier commencé avec un autre `corpus_v2.txt`.
2. Choisir à l'oreille les voix des places 1 et 11 : `tts-server/cache/voix-v2-mesure/wav/<voix>/*.wav` (mêmes phrases
   pour toutes les voix). La mesure du 24/12 place fr-08 en dernier sur les sons faibles (51/63) et fr-06 devant
   (59/63) ; fr-19 fait 63/63, fr-07 58/63. Pour changer : `VOIX="javert fr-19 fr-35 fr-11 fr-10 fr-29 fr-23 fr-26
   fr-32 fr-20 fr-21 fr-06"` devant chaque commande ci-dessous (toujours au même rang ; les places gardent les noms
   charles et estelle dans le modèle, voir `NOMS` dans le script).
3. PC branché, sans mise en veille (Paramètres > Alimentation : « Jamais »), et ce qui prend de la mémoire fermé :
   chaque processus prend ~1,9 Go ; 3 processus demandent ~6 Go libres (16 Go au total sur ce PC, ~8 Go libres
   d'habitude). 4 processus ne vont pas plus vite (Whisper occupe déjà tout le processeur) : garder `P=3`.

### Enregistrements (~6 h par voix, ~3 jours pour les 12)

    ETAPE=generation bash entrainement-voix/entrainer_groupe_v2.sh

Voix par voix, 3 processus par voix. Une voix s'arrête à 90 min de parole gardée (`CIBLE_MIN`) ou à la fin de la
réserve (fr-08 parle vite : elle finira vers 75 min). Le script s'arrête si une voix est interrompue.

Reprendre après une coupure (courant, mise à jour, Ctrl+C) : relancer **la même commande**. Les lignes déjà gardées ou
rejetées sont sautées, rien n'est refait (au plus la phrase en cours par processus).

Une seule voix, à la main (même commande pour reprendre) :

    for i in 0 1 2; do HF_HUB_OFFLINE=1 PYTHONIOENCODING=utf-8 THREADS=4 tts-server/.venv/Scripts/python.exe \
      entrainement-voix/generer_v2.py fr-07 $i 3 >> entrainement-voix/generer_v2_fr-07_$i.log 2>&1 & done; wait

Suivre :
- `tail -f entrainement-voix/generer_v2_fr-07_0.log` (une ligne par phrase : gardée ou rejetée, raison, minutes
  gardées) ;
- minutes gardées : `awk -F'\t' '{s+=$2} END{print s/60}' entrainement-voix/donnees/v2/fr-07/durees.tsv` ;
- rejets à réécouter : `donnees/v2/<voix>/rejets/` et `rejets.tsv` (raison : `lettres 0.12`, `mot clairière ->
  carriere`, durée) ; chaque prise : `prises.tsv`.

Arrêter : Ctrl+C dans la fenêtre Git Bash, puis vérifier qu'il ne reste rien (PowerShell) :
`Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? CommandLine -like '*generer_v2*' |
% { Stop-Process -Id $_.ProcessId -Force }`.

### Entraînement (~1 h 30 par époque sur la RTX 3050 : ~2 jours pour 30 époques, ~3 jours pour 50)

    ETAPE=entrainement EPOCHS=50 bash entrainement-voix/entrainer_groupe_v2.sh

- Refusé tant qu'une voix n'a pas fini ses enregistrements (`FORCE=1` pour passer outre).
- Premier lancement : départ du modèle publié (`runs/groupe/run/lightning_logs/version_1/checkpoints/last.ckpt`,
  export du 21/12 19:54 = `modeles/v1`) avec `--model.warmstart_ckpt` : tous les poids, voix comprises, optimiseur neuf,
  taux d'apprentissage repris à 2e-4 et ramené à 5 % sur les `EPOCHS` époques. Pas `--ckpt_path` sur le point v1 :
  il reprendrait aussi le taux de fin de v1 (1e-5, 20 fois plus bas), trop bas pour apprendre les nouveaux sons.
  `LR=1e-4` pour un affinage plus doux (taux du générateur seulement). Arguments vérifiés le 24/12 (`--print_config`).
- Coupure : relancer **la même commande** ; l'entraînement reprend de `runs/groupe-v2/run/.../last.ckpt` (validation
  à chaque époque : on perd au plus une époque). Ne pas changer `EPOCHS` en cours de route (la pente du taux en dépend).
- Carte graphique occupée en continu (4 Go, lots de 6) : pas de jeu ni d'autre calcul sur la carte pendant ce temps.
- Suivre : `tail -c 400 /c/Users/Josselin/Documents/voix-entrainement/runs/groupe-v2/entrainement.log`.
- Garde-fou du plan (~30 époques) : exporter le dernier point sans arrêter l'entraînement, et passer le banc d'écoute :

      W=/c/Users/Josselin/Documents/voix-entrainement
      CK=$(ls -t $W/runs/groupe-v2/run/lightning_logs/*/checkpoints/last.ckpt | head -1)
      mkdir -p entrainement-voix/modeles/v2-essai
      $W/.venv/Scripts/python.exe -m piper_tts.train.export_onnx --checkpoint "$CK" \
        --output-file entrainement-voix/modeles/v2-essai/fr_FR-sylvestre_groupe-medium.onnx
      cp $W/runs/groupe-v2/config.json entrainement-voix/modeles/v2-essai/fr_FR-sylvestre_groupe-medium.onnx.json

  puis `tts-server/cache/banc-ecoute/ecoute.py` sur ce fichier (il lit `prototype-ocr/voix/…` : en faire une copie
  qui lit `modeles/v2-essai/…` ; ses voix fr-32, javert et fr-29 gardent leurs numéros 8, 0 et 5).
- Fin : export dans `modeles/v2/` ; v1 reste dans `modeles/v1` et sur le site tant que v2 n'a pas passé les bancs.
  En cas de remplacement, la fiche des voix de la page (`groupe-charles`, licence « VCTK », clarté, âge) est à mettre
  à jour pour les voix des places 1 et 11 : numéros et noms dans le modèle inchangés ; licence (CML-TTS, CC BY 4.0),
  clarté et âge à corriger.
