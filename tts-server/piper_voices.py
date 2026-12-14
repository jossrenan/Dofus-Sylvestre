"""Voix françaises Piper (https://github.com/OHF-voice/piper1-gpl), modèles de rhasspy/piper-voices.

Modèles attendus dans tts-server/piper-voices/ (exclu de git, voir le README) :
  fr_FR-mls-medium    125 lecteurs du jeu Multilingual LibriSpeech (CC BY 4.0)
  fr_FR-upmc-medium   Jessica et Pierre, corpus UPMC (CC BY-SA 4.0)
  fr_FR-siwis-medium  corpus SIWIS (CC BY 4.0)
  fr_FR-gilles-low    « French single speaker » (CC0)
Les modèles absents sont simplement ignorés.
"""

import io
import json
import wave
from pathlib import Path

DIR = Path(__file__).parent / "piper-voices"

# nom du modèle -> (préfixe des voix, licence du jeu de données)
MODELS = {
    "fr_FR-mls-medium": ("piper-mls-", "CC BY 4.0 (Multilingual LibriSpeech)"),
    "fr_FR-upmc-medium": ("piper-", "CC BY-SA 4.0 (UPMC)"),
    "fr_FR-siwis-medium": ("piper-siwis", "CC BY 4.0 (SIWIS)"),
    "fr_FR-gilles-low": ("piper-gilles", "CC0"),
}


class PiperBank:
    def __init__(self):
        self.voices = {}   # nom -> (fichier du modèle, n° de locuteur ou None)
        self.licence = {}  # nom -> licence
        self.loaded = {}   # fichier -> PiperVoice chargé
        try:
            import piper  # noqa: F401
        except ImportError:
            return
        for model, (prefix, licence) in MODELS.items():
            onnx = DIR / f"{model}.onnx"
            if not onnx.exists():
                continue
            speakers = json.loads(onnx.with_suffix(".onnx.json").read_text(encoding="utf-8")).get("speaker_id_map") or {}
            if speakers:
                for spk, sid in speakers.items():
                    self.voices[prefix + spk] = (onnx, sid)
                    self.licence[prefix + spk] = licence
            else:
                self.voices[prefix] = (onnx, None)
                self.licence[prefix] = licence

    def names(self):
        return list(self.voices)

    def synthesize(self, text: str, name: str) -> bytes:
        from piper import PiperVoice, SynthesisConfig
        onnx, sid = self.voices[name]
        if onnx not in self.loaded:
            self.loaded[onnx] = PiperVoice.load(str(onnx))
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            self.loaded[onnx].synthesize_wav(text, w, syn_config=SynthesisConfig(speaker_id=sid))
        return buf.getvalue()
