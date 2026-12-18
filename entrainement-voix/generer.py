"""Corpus d'entraînement d'une voix : Pocket TTS lit corpus.txt + repliques.txt, Whisper vérifie
chaque phrase ; seules les phrases bien prononcées sont gardées (metadata.csv au format Piper).

    ..\\tts-server\\.venv\\Scripts\\python.exe generer.py estelle [part nparts]
Reprend là où il s'est arrêté. Sortie : donnees/<voix>/wav/*.wav et metadata.csv.
"""
import re, sys, time, unicodedata
from math import gcd
from pathlib import Path
import numpy as np, scipy.io.wavfile, scipy.signal

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "tts-server"))
from clarte_auto import norm_words  # noqa: E402

VOICE = sys.argv[1]
PART, NPART = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)  # partage entre processus
SEUIL = 0.10        # au plus 10 % de lettres fausses : un nom du lore mal orthographié par Whisper passe,
                    # un mot avalé ou déformé non


def cer(ref: str, hyp: str) -> float:
    """Erreurs par lettre (sans espaces ni accents) : Whisper écrit mal Hélioboros, mais l'entend."""
    a, b = "".join(norm_words(ref)), "".join(norm_words(hyp))
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (x != y))
    return d[-1] / max(1, len(a))
out = HERE / "donnees" / VOICE
(out / "wav").mkdir(parents=True, exist_ok=True)
lines = [l.strip() for f in ("corpus.txt", "repliques.txt") for l in (HERE / f).read_text(encoding="utf-8").splitlines() if l.strip()]
meta_p, rej_p = out / "metadata.csv", out / "rejets.txt"
done = {l.split("|")[0] for l in meta_p.read_text(encoding="utf-8").splitlines()} if meta_p.exists() else set()
rej = set(rej_p.read_text(encoding="utf-8").splitlines()) if rej_p.exists() else set()

from pocket_tts import TTSModel
from transformers import pipeline
model = TTSModel.load_model(language="french", quantize=False)
prompt = VOICE
if re.fullmatch(r"fr-\d\d", VOICE):            # voix françaises CML-TTS (CC BY 4.0) : enregistrement, clonage requis
    import json
    ids = json.loads((HERE.parent / "tts-server" / "voix_cml_fr.json").read_text(encoding="utf-8"))["ids"]
    prompt = f"hf://kyutai/tts-voices/cml-tts/fr/{ids[int(VOICE[3:]) - 1]}_enhanced.wav"
state = model.get_state_for_audio_prompt(prompt)
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
sr = model.sample_rate
t0, kept = time.time(), len(done)
import os
LIMITE = int(os.environ.get("LIMITE", "0"))      # essai : s'arrêter après les LIMITE premières phrases
for i, text in enumerate(lines):
    if LIMITE and i >= LIMITE:
        break
    name = f"{VOICE}_{i:04d}"
    if i % NPART != PART or name + ".wav" in done or name in rej:
        continue
    best = None
    for essai in range(3):                       # Pocket varie d'un tirage à l'autre : 3 essais
        x = model.generate_audio(state, text).numpy().astype(np.float32)
        g = gcd(sr, 16000)
        hyp = asr({"raw": scipy.signal.resample_poly(x, 16000 // g, sr // g).astype(np.float32), "sampling_rate": 16000},
                  generate_kwargs={"language": "french", "task": "transcribe"})["text"]
        e = cer(text, hyp)
        if best is None or e < best[0]:
            best = (e, x)
        if e <= 0.03:
            break
    e, x = best
    if e <= SEUIL:
        scipy.io.wavfile.write(out / "wav" / (name + ".wav"), sr, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        with meta_p.open("a", encoding="utf-8", newline="\n") as f:
            f.write(f"{name}.wav|{text}\n")
        with (out / "erreurs.tsv").open("a", encoding="utf-8", newline="\n") as f:
            f.write(f"{name}\t{e:.3f}\n")
        kept += 1
    else:
        (out / "rejets").mkdir(exist_ok=True)
        scipy.io.wavfile.write(out / "rejets" / (name + ".wav"), sr, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        with rej_p.open("a", encoding="utf-8", newline="\n") as f:
            f.write(name + "\n")
    print(f"[{i + 1}/{len(lines)}] erreurs {e:.2f} {'gardée' if e <= SEUIL else 'REJETÉE'}  ({kept} gardées, {time.time() - t0:.0f} s)", flush=True)
print("FIN", kept)
