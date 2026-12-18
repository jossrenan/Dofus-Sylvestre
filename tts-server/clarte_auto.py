"""Clarté des voix : chaque voix dit quelques répliques de PNJ, Whisper les retranscrit,
et l'on compte les mots perdus ou déformés (taux d'erreur de mots, WER).

Pourquoi : certaines voix (surtout Piper MLS) avalent ou changent des mots
(« qui aiment la chair fraîche » -> « qui me sont lâchèrent fraîches »). La note de qualité
(UTMOS) ne le voit pas : elle juge le son, pas le texte. Une voix peu claire n'est plus attribuée.

Modèle : openai/whisper-small (licence MIT, ~1 Go au premier lancement).
Le serveur de voix doit tourner (les phrases sont produites par lui, comme en jeu).
Sortie : champ « clarte » (0 à 1, 1 = tout compris) ajouté à tts-server/voix_auto.json.

Lancer depuis le dossier du projet (~20 min pour 156 voix) :
    tts-server\\.venv\\Scripts\\python.exe tts-server\\clarte_auto.py [préfixe, ex. fr-]
"""

import io
import os
import json
import re
import sys
import time
import unicodedata
import urllib.request
from math import gcd
from pathlib import Path

import numpy as np
import scipy.io.wavfile
import scipy.signal

HERE = Path(__file__).parent
OUT = HERE / "voix_auto.json"
SERVER = os.environ.get("SERVEUR_VOIX", "http://127.0.0.1:8765")

# Répliques typiques : phrase longue, ponctuation, noms propres du jeu.
PHRASES = [
    "Tu savais que le zaap d'Astrub était connecté à une cité lointaine habitée par des Crocodailles "
    "invisibles qui aiment la chair fraîche ?",
    "La milice ne fait rien, alors c'est moi qui monte la garde !",
    "Grâce à mes binocles spéciales, je vois tout.",
    "Ramène-moi trois plumes de Tofu et je t'apprendrai un secret que peu d'aventuriers connaissent.",
]


def norm_words(t: str):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", t)


def wer(ref, hyp):
    d = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, d[0] = d[0], i
        for j, h in enumerate(hyp, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (r != h))
    return d[-1] / max(1, len(ref))


def tts(voice: str, text: str) -> np.ndarray:
    req = urllib.request.Request(SERVER + "/tts", data=json.dumps({"text": text, "voice": voice}).encode(),
                                 headers={"Content-Type": "application/json"})
    sr, x = scipy.io.wavfile.read(io.BytesIO(urllib.request.urlopen(req, timeout=120).read()))
    x = x.astype(np.float32) / 32768.0
    g = gcd(sr, 16000)
    return scipy.signal.resample_poly(x, 16000 // g, sr // g).astype(np.float32)


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    voices = json.load(urllib.request.urlopen(SERVER + "/voices"))
    voices = voices.get("voices", voices) if isinstance(voices, dict) else voices
    names = [v if isinstance(v, str) else v.get("name") or v.get("id") for v in voices]
    if len(sys.argv) > 1:                            # ex. « fr- » : seulement les voix dont le nom commence ainsi
        names = [n for n in names if n.startswith(sys.argv[1])]
    from transformers import pipeline
    asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    refs = [norm_words(p) for p in PHRASES]
    t0 = time.time()
    for k, v in enumerate(names, 1):
        try:
            errs = []
            for p, ref in zip(PHRASES, refs):
                hyp = asr({"raw": tts(v, p), "sampling_rate": 16000},
                          generate_kwargs={"language": "french", "task": "transcribe"})["text"]
                errs.append(wer(ref, norm_words(hyp)))
        except Exception as e:                       # voix indisponible : pas de note
            print(f"{v} : ignorée ({e})")
            continue
        # Les noms propres (zaap, Crocodailles, Tofu) coûtent à toutes les voix : la note est relative.
        # une transcription qui part en boucle peut dépasser 100 % d'erreurs : plancher à 0
        out.setdefault(v, {})["clarte"] = round(max(0.0, 1 - sum(min(e, 1.0) for e in errs) / len(errs)), 3)
        print(f"[{k}/{len(names)}] {v} : clarté {out[v]['clarte']}  ({time.time() - t0:.0f} s)")
        if k % 10 == 0:
            OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    cl = sorted(a["clarte"] for a in out.values() if "clarte" in a)
    if cl:
        print(f"Clarté : min {cl[0]}, médiane {cl[len(cl) // 2]}, max {cl[-1]}.")


if __name__ == "__main__":
    main()
