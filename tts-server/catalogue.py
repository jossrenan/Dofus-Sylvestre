"""Construit voix_catalogue.json : une fiche par voix, pour choisir automatiquement une voix cohérente.

Pour chaque voix : moteur, sexe (« F »/« M »), d'où vient ce sexe (métadonnées du jeu de
données, ou hauteur mesurée), hauteur médiane en Hz, registre (grave/moyen/aigu), langue
d'origine de la voix et licence. Un échantillon est aussi écrit dans tts-server/echantillons/.

Lancer depuis le dossier du projet (environ 5 minutes) :
    tts-server\\.venv\\Scripts\\python.exe tts-server\\catalogue.py
"""

import io
import json
import sys
from pathlib import Path

import numpy as np
import scipy.io.wavfile

sys.path.insert(0, str(Path(__file__).parent))
import server  # noqa: E402

HERE = Path(__file__).parent
PHRASE = "Rêve le monde, mortel. Ignore ce pâle reflet que l'on nomme réalité."

# Voix du catalogue Pocket : jeu de données d'origine -> (licence, langue d'origine)
POCKET_SOURCES = {
    "vctk": ("CC BY 4.0", "anglais"),
    "expresso": ("CC BY-NC 4.0 (non commercial)", "anglais"),
    "ears": ("CC BY-NC 4.0 (non commercial)", "anglais"),
    "voice-donations": ("CC0", "anglais"),
    "voice-zero": ("voir kyutai/tts-voices", "anglais"),
    "alba-mackenna": ("voir kyutai/tts-voices", "anglais"),
    "unmute-prod-website": ("voir kyutai/tts-voices", "français"),
}
POCKET_LANG = {"giovanni": "italien", "lola": "espagnol", "juergen": "allemand",
               "daan": "néerlandais", "rafael": "portugais"}


def median_f0(wav: bytes) -> float:
    """Hauteur médiane des passages voisés (autocorrélation sur des trames de 40 ms)."""
    sr, x = scipy.io.wavfile.read(io.BytesIO(wav))
    x = x.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x /= (np.abs(x).max() or 1.0)
    n, hop = int(0.04 * sr), int(0.01 * sr)
    lo, hi = int(sr / 400), int(sr / 60)  # hauteurs de 60 à 400 Hz
    f0 = []
    for i in range(0, len(x) - n, hop):
        f = x[i:i + n] - x[i:i + n].mean()
        if np.sqrt((f ** 2).mean()) < 0.03:
            continue
        ac = np.correlate(f, f, "full")[n - 1:]
        if ac[0] <= 0:
            continue
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] / ac[0] > 0.45:
            f0.append(sr / lag)
    return float(np.median(f0)) if f0 else 0.0


def sexe_sur(fiche) -> bool:
    """La mesure de hauteur seule se trompe dans 14 % des cas (testé sur 125 voix étiquetées) :
    hors métadonnées, on ne la croit que loin de la zone ambiguë ; avec métadonnées, on signale
    les voix dont la hauteur contredit franchement l'étiquette (voix générée peu fidèle ?)."""
    f0, sexe = fiche["hauteur"], fiche.get("sexe")
    if not f0 or not sexe:
        return False
    if fiche["sexe_source"] == "jeu de données":
        return f0 >= 150 if sexe == "F" else f0 < 180
    return f0 < 135 or f0 > 185


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    mls = json.loads((HERE / "sexes_mls_fr.json").read_text(encoding="utf-8"))["sexe"]
    try:
        from pocket_tts.utils.utils import _ORIGINS_OF_PREDEFINED_VOICES as origins
    except ImportError:
        origins = {}
    engine = server.Engine("french", quantize=True)
    out = HERE / "echantillons"
    out.mkdir(exist_ok=True)
    cat = {}
    for name in engine.voice_names():
        try:
            wav = engine.synthesize(PHRASE, name)
        except Exception as e:
            print(f"{name} : ÉCHEC ({e})")
            continue
        (out / f"{name}.wav").write_bytes(wav)
        f0 = round(median_f0(wav))
        fiche = {"hauteur": f0}
        if name in engine.piper.voices:
            fiche.update(moteur="piper", langue="français", licence=engine.piper.licence[name])
            spk = name.removeprefix("piper-mls-")
            if spk != name and spk in mls:
                fiche.update(sexe=mls[spk], sexe_source="jeu de données")
        elif name in server.CML_VOICES:
            vid = server.CML_VOICES[name].rsplit("/", 1)[1].split("_")[0]
            fiche.update(moteur="pocket", langue="français", licence="CC BY 4.0 (CML-TTS)")
            if vid in mls:
                fiche.update(sexe=mls[vid], sexe_source="jeu de données")
        else:
            src = origins.get(name, "").removeprefix("hf://kyutai/tts-voices/").split("/")[0]
            licence, langue = POCKET_SOURCES.get(src, ("voir kyutai/tts-voices", "?"))
            fiche.update(moteur="pocket", langue=POCKET_LANG.get(name, langue), licence=licence)
        if "sexe" not in fiche and f0:
            fiche.update(sexe="M" if f0 < 165 else "F", sexe_source="hauteur mesurée")
        fiche["sexe_sur"] = sexe_sur(fiche)
        # registre relatif au sexe : sert à distinguer un vieux sage d'un jeune guerrier, etc.
        if f0 and fiche.get("sexe") == "M":
            fiche["registre"] = "grave" if f0 < 105 else "aigu" if f0 > 135 else "moyen"
        elif f0:
            fiche["registre"] = "grave" if f0 < 175 else "aigu" if f0 > 220 else "moyen"
        cat[name] = fiche
        print(name, fiche)
    (HERE / "voix_catalogue.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
    sexes = [f.get("sexe") for f in cat.values()]
    print(f"{len(cat)} voix : {sexes.count('F')} femmes, {sexes.count('M')} hommes.")


if __name__ == "__main__":
    main()
