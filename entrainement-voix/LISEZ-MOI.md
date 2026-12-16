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
