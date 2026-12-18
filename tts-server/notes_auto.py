"""Notes automatiques des voix : qualité perçue, âge et sexe estimés par des modèles.

- Qualité : UTMOS (prédiction de note d'écoute de 1 à 5 ; utmos-pytorch, licence MIT).
- Âge et sexe : modèle d'audEERING wav2vec2-large-robust-6-ft-age-gender (âge en années ;
  femme / homme / enfant). Licence CC BY-NC-SA 4.0 : usage non commercial seulement.
Les deux modèles ont été entraînés surtout sur de l'anglais : ce sont des estimations,
d'où la mesure de fiabilité affichée à la fin (sur les voix dont le sexe est connu par leur corpus).

Entrée : les échantillons de tts-server/echantillons/ (catalogue.py les génère).
Sortie : tts-server/voix_auto.json. Tes notes de l'atelier restent prioritaires.

Lancer depuis le dossier du projet (quelques minutes, ~750 Mo de modèles au premier lancement) :
    tts-server\\.venv\\Scripts\\python.exe tts-server\\notes_auto.py
"""

import json
import sys
import time
from math import gcd
from pathlib import Path

import numpy as np
import scipy.io.wavfile
import scipy.signal
import torch
import torch.nn as nn

HERE = Path(__file__).parent
SAMPLES = HERE / "echantillons"
OUT = HERE / "voix_auto.json"
AGE_MODEL = "audeering/wav2vec2-large-robust-6-ft-age-gender"


def load_16k(path: Path) -> np.ndarray:
    sr, x = scipy.io.wavfile.read(path)
    x = x.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if np.abs(x).max() > 1.5:          # entiers 16 bits
        x /= 32768.0
    if sr != 16000:
        g = gcd(sr, 16000)
        x = scipy.signal.resample_poly(x, 16000 // g, sr // g).astype(np.float32)
    return x


def age_gender_model():
    from transformers import Wav2Vec2Processor
    from transformers.models.wav2vec2.modeling_wav2vec2 import Wav2Vec2Model, Wav2Vec2PreTrainedModel

    class ModelHead(nn.Module):
        def __init__(self, config, num_labels):
            super().__init__()
            self.dense = nn.Linear(config.hidden_size, config.hidden_size)
            self.dropout = nn.Dropout(config.final_dropout)
            self.out_proj = nn.Linear(config.hidden_size, num_labels)

        def forward(self, x):
            return self.out_proj(self.dropout(torch.tanh(self.dense(self.dropout(x)))))

    class AgeGenderModel(Wav2Vec2PreTrainedModel):
        def __init__(self, config):
            super().__init__(config)
            self.config = config
            self.wav2vec2 = Wav2Vec2Model(config)
            self.age = ModelHead(config, 1)
            self.gender = ModelHead(config, 3)
            self.post_init()

        def forward(self, input_values):
            h = self.wav2vec2(input_values)[0].mean(dim=1)
            return self.age(h), torch.softmax(self.gender(h), dim=1)

    processor = Wav2Vec2Processor.from_pretrained(AGE_MODEL)
    model = AgeGenderModel.from_pretrained(AGE_MODEL).eval()
    return processor, model


def age_class(years: float) -> str:
    return "jeune" if years < 28 else "âgé" if years > 55 else "adulte"


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    files = sorted(SAMPLES.glob("*.wav"))
    if not files:
        print("Aucun échantillon : lance d'abord tts-server\\catalogue.py.")
        return
    from utmos_pytorch import UTMOSScoreTorch
    t = time.time()
    utmos = UTMOSScoreTorch(device="cpu")
    processor, agm = age_gender_model()
    print(f"Modèles chargés en {time.time() - t:.0f} s. {len(files)} voix à noter.")
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}  # garde la clarté (clarte_auto.py)
    for f in files:
        x = load_16k(f)
        with torch.no_grad():
            q = float(utmos(torch.from_numpy(x)[None]).squeeze())
            inp = processor(x, sampling_rate=16000, return_tensors="pt").input_values
            age, g = agm(inp)
        p = g[0].tolist()                                  # femme, homme, enfant
        k = int(np.argmax(p))
        years = float(age[0, 0]) * 100
        out.setdefault(f.stem, {}).update({"qualite_auto": round(q, 2), "age_auto": round(years), "age_estime": age_class(years),
                       "sexe_auto": ["F", "M", "enfant"][k], "sexe_auto_p": round(p[k], 3)})
        print(f.stem, out[f.stem])
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")

    # Fiabilité : comparaison avec le sexe connu par le corpus (voix Piper MLS)
    cat = json.loads((HERE / "voix_catalogue.json").read_text(encoding="utf-8"))
    ok = n = 0
    for v, a in out.items():
        c = cat.get(v, {})
        if c.get("sexe_source") == "jeu de données":
            n += 1
            ok += a["sexe_auto"] == c["sexe"]
    if n:
        print(f"Sexe estimé conforme au corpus : {ok}/{n} ({100 * ok / n:.0f} %).")
    qs = sorted(a["qualite_auto"] for a in out.values())
    print(f"Qualité estimée : min {qs[0]}, médiane {qs[len(qs) // 2]}, max {qs[-1]}.")


if __name__ == "__main__":
    main()
