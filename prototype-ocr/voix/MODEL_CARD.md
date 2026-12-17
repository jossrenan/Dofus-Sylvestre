# Voix « sylvestre_estelle » (Piper, medium, 22 050 Hz)

Voix entraînée par le projet Dofus Sylvestre pour le mode « sans installation » de la page Voix des PNJ.
Méthode et scripts : `entrainement-voix/` du dépôt.

- **Point de départ** : checkpoint Piper français « siwis medium » (rhasspy/piper-checkpoints),
  jeu de données SIWIS, licence CC BY 4.0.
- **Audio d'entraînement** : 572 phrases (37 min) lues par Pocket TTS (Kyutai, modèle CC BY 4.0) avec la voix
  « estelle » (enregistrement publié par Kyutai en CC0), chacune vérifiée par Whisper small.
  Textes : le livret du projet et des répliques écrites pour l'occasion.
- **Entraînement** : 250 passages, lots de 6, RTX 3050 portable.
- **Mesures** (Whisper, moyenne de 3) : clarté 0,832 à hauteur normale, 0,819 en grave (× 0,88),
  0,767 en aigu (× 1,12, non utilisée) ; qualité UTMOS en validation ≈ 3,1.
- **Licence** : CC BY 4.0. Attribution : SIWIS (base), Kyutai (Pocket TTS, voix estelle), projet Dofus Sylvestre.
