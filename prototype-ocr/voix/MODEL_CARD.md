# Voix « sylvestre_groupe » (Piper, medium, 22 050 Hz, 11 voix utilisées)

Modèle à plusieurs voix entraîné par le projet Dofus Sylvestre pour la page Voix des PNJ (lu dans le navigateur).
Méthode et scripts : `entrainement-voix/` du dépôt (`entrainer_groupe.sh`).

- **Point de départ** : checkpoint Piper français « siwis medium » (rhasspy/piper-checkpoints), jeu de données SIWIS, CC BY 4.0.
- **Audio d'entraînement** : 7 079 phrases lues par Pocket TTS (Kyutai, modèle CC BY 4.0), chacune vérifiée par Whisper small,
  avec 12 voix : Javert (dons de voix Kyutai, CC0), Charles (VCTK, CC BY 4.0, Centre for Speech Technology Research,
  université d'Édimbourg), neuf lecteurs français du jeu de données CML-TTS (CC BY 4.0, via kyutai/tts-voices :
  fr-35, fr-11, fr-10, fr-29, fr-23, fr-26, fr-32, fr-20, fr-21), et Estelle (places 0 à 11 sur 16).
  Textes : le livret du projet et des répliques écrites pour l'occasion.
- **Entraînement** : 60 époques, lots de 6, RTX 3050 portable (version du 21/12/2026).
- **Mesures** (Whisper small, hauteur normale) : de 0,77 à 0,91, médiane 0,83 pour les 11 voix utilisées.
  Estelle (0,62 dans ce modèle) n'est pas utilisée par la page.
- **Licence** : CC BY 4.0. Attribution : SIWIS (base), Kyutai (Pocket TTS, voix Javert), CML-TTS, VCTK, projet Dofus Sylvestre.
