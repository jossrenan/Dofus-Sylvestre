"""Clarté (Whisper) des voix Piper du mode « sans installation » et de leurs variantes de hauteur.

Variante r : phrase produite plus lentement (length_scale = r), puis lue r fois plus vite
(fréquence d'échantillonnage × r) : même débit, hauteur × r. C'est ce que fait la page.
Même méthode que clarte_auto.py (Whisper small, mêmes répliques), sans passer par le serveur.
Modèles attendus dans tts-server/piper-voices/ (dont fr_FR-tom-medium et fr_FR-mls_1840-low).
Sortie : tts-server/clarte_navigateur.json, reprise par fiche_voix.py.

Voix entraînées par le projet : ajouter « nom=chemin/modele.onnx » à la commande.
Lancer depuis le dossier du projet (~15 min) :
    tts-server\\.venv\\Scripts\\python.exe tts-server\\clarte_navigateur.py
"""
import io, json, sys, wave, time
from math import gcd
from pathlib import Path
import numpy as np, scipy.signal
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tts-server"))
import clarte_auto as ca
from piper import PiperVoice, SynthesisConfig
D = ROOT / "tts-server" / "piper-voices"
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
models = {}
def synth(model, sid, text, r):
    if model not in models: models[model] = PiperVoice.load(model if model.endswith(".onnx") else str(D / f"{model}.onnx"))
    v = models[model]; buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        v.synthesize_wav(text, w, syn_config=SynthesisConfig(speaker_id=sid, length_scale=r))
    buf.seek(0)
    with wave.open(buf) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    sr2 = int(round(sr * r)); g = gcd(sr2, 16000)
    return scipy.signal.resample_poly(x, 16000 // g, sr2 // g).astype(np.float32)
from transformers import pipeline
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
refs = [ca.norm_words(p) for p in ca.PHRASES]
cases = [(n, m, s, r) for n, m, s in [("siwis", "fr_FR-siwis-medium", None), ("pierre", "fr_FR-upmc-medium", 1), ("jessica", "fr_FR-upmc-medium", 0),
          ("gilles", "fr_FR-gilles-low", None), ("tom", "fr_FR-tom-medium", None), ("mls1840", "fr_FR-mls_1840-low", None)]
         for r in (0.88, 1.0, 1.12)]
# Voix entraînées par le projet : « nom=chemin/modele.onnx » en arguments (« nom=chemin.onnx#3 » pour la voix 3
# d'un modèle à plusieurs voix) ; mesurées seules, ajoutées au fichier.
OUT = ROOT / "tts-server" / "clarte_navigateur.json"
if len(sys.argv) > 1:
    def _arg(a):
        n, m = a.split("=", 1)
        m, _, sid = m.partition("#")
        return n, m, int(sid) if sid else None
    cases = [(*_arg(a), r) for a in sys.argv[1:] for r in (0.88, 1.0, 1.12)]
res = json.loads(OUT.read_text(encoding="utf-8")) if len(sys.argv) > 1 and OUT.exists() else {}
for n, m, s, r in cases:
    t = time.time(); errs = []
    for p, ref in zip(ca.PHRASES, refs):
        hyp = asr({"raw": synth(m, s, p, r), "sampling_rate": 16000}, generate_kwargs={"language": "french", "task": "transcribe"})["text"]
        errs.append(ca.wer(ref, ca.norm_words(hyp)))
    c = round(max(0.0, 1 - sum(min(e, 1) for e in errs) / len(errs)), 3)
    res[f"{n}@{r}"] = c; print(f"{n:8} r={r:<5} clarté {c}  ({time.time()-t:.0f} s)")
OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
