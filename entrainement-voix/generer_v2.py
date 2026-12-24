"""Enregistrements v2 d'une voix (docs/plan-voix-v2.md, corpus_v2.md) : Pocket TTS lit corpus_v2.txt, Whisper small
vérifie chaque prise, seules les prises justes sont gardées (metadata.csv au format Piper).

    tts-server/.venv/Scripts/python.exe entrainement-voix/generer_v2.py <voix> [part nparts]

Plusieurs processus par voix (part = 0..nparts-1) se partagent les lignes et le compte des minutes gardées.
Reprend là où il s'est arrêté (lignes déjà gardées ou rejetées sautées). Sortie hors dépôt :
donnees/v2/<voix>/ : wav/<voix>_<ligne>.wav, metadata.csv (« fichier.wav|texte envoyé »), durees.tsv, erreurs.tsv,
rejets.tsv, rejets/ (la meilleure prise rejetée, pour réécouter).

Une prise est gardée si :
1. moins de SEUIL (10 %) de lettres diffèrent entre Whisper et corpus_v2_ref.txt (pour les 73 lignes à tic, le
   meilleur des deux textes de référence : français ou tic tel qu'écrit dans le jeu) ;
2. contrôle strict : chaque mot choisi pour un son faible (cible « strict » de corpus_v2_couverture.json) est entendu
   par Whisper avec son groupe écrit (« bouclier » et non « boucrier », « ombre » et non « ondre ») ;
3. sa durée de parole (silences de début et de fin retirés) ne dépasse pas 2,5 fois l'estimation (bafouillage, boucle).
Jusqu'à ESSAIS prises (3) ; on s'arrête dès qu'une prise est gardée avec au plus BON (6 %) de lettres fausses,
ou dès qu'une prise gardable reçoit de Whisper la même transcription qu'une prise précédente, aux majuscules et à
la ponctuation près (l'écart vient alors de son orthographe d'un nom, un nouveau tirage n'y change rien) ; sinon on
garde la meilleure prise qui passe. v1 s'arrêtait à 3 % : l'essai du 24/12 (fr-29, 20 lignes) montre des prises à 4-7 % transcrites à
l'identique trois fois de suite ; les deux règles divisent les prises par ~1,7 sans changer la qualité gardée.

Audio v1 réutilisé : si donnees/<voix>/metadata.csv (v1) a déjà enregistré exactement ce texte, la prise v1 est
retranscrite et passe les mêmes contrôles ; si elle passe, elle est copiée sans rien générer.

Arrêt : quand la voix a CIBLE_MIN minutes de parole gardées (90), toutes parts confondues. Lignes 1 à
reserve_premiere_ligne - 1 d'abord, puis la réserve. « FIN » en dernière ligne du journal.

Réglages (variables d'environnement) : CIBLE_MIN=90, ESSAIS=3, SEUIL=0.10, BON=0.06, STRICT=1 (0 : sans contrôle
des mots), LIRE_TIC=envoye|jeu (jeu : pour les lignes à tic, la voix maître lit le tic tel qu'écrit dans le jeu
au lieu du texte réécrit pour espeak ; le texte appris reste celui de corpus_v2.txt), THREADS=4 (fils de Whisper),
MAITRE=maitre_v2.json (graphies pour la voix maître seule, voir plus bas), LIMITE=0 (essai : n'en faire que LIMITE
lignes), DEBUT=1 (essai : commencer à cette ligne), LIGNES (essai : « 1-5,600-609 », seulement ces lignes),
SORTIE=donnees/v2, WHISPER=cpu.
Mettre HF_HUB_OFFLINE=1 : Pocket, les voix et Whisper sont en cache.
"""
import json
import os
import re
import shutil
import sys
import time
import warnings
from math import gcd
from pathlib import Path

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from controle_v2 import cer, lettres, mot_entendu  # noqa: E402

VOICE = sys.argv[1]
PART, NPART = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
ENV = os.environ.get
CIBLE_S = float(ENV("CIBLE_MIN", "90")) * 60
ESSAIS, SEUIL, BON = int(ENV("ESSAIS", "3")), float(ENV("SEUIL", "0.10")), float(ENV("BON", "0.06"))
STRICT, LIRE_TIC, THREADS = ENV("STRICT", "1") == "1", ENV("LIRE_TIC", "envoye"), int(ENV("THREADS", "4"))
LIMITE, DEBUT = int(ENV("LIMITE", "0")), int(ENV("DEBUT", "1"))
LIGNES = {n for a, _, b in (x.partition("-") for x in ENV("LIGNES", "").split(",") if x) for n in range(int(a), int(b or a) + 1)}
DUREE_MAX = 2.5                                   # × l'estimation (corpus_v2.py, étalonnée sur l'audio v1)

dit = (HERE / "corpus_v2.txt").read_text(encoding="utf-8").splitlines()
ref = (HERE / "corpus_v2_ref.txt").read_text(encoding="utf-8").splitlines()
assert len(dit) == len(ref), "corpus_v2.txt et corpus_v2_ref.txt doivent avoir le même nombre de lignes"
cov = json.loads((HERE / "corpus_v2_couverture.json").read_text(encoding="utf-8"))
RESERVE = cov["reserve_premiere_ligne"]
ET = cov["etalonnage"]
STRICTS = {e["ligne"]: [c for c in e["cibles"] if c["strict"]] for e in cov["cibles_par_phrase"]}
TIC = {e["ligne"]: e["ref_tic"] for e in cov["refs_avec_tic"]}
# Graphies pour la voix maître seule (Pocket lit autrement qu'espeak) : {"mot tel qu'envoyé": "mot pour Pocket"},
# remplacé en mot entier, majuscule initiale gardée. Le texte appris par l'élève reste celui de corpus_v2.txt.
_mp = HERE / ENV("MAITRE", "maitre_v2.json")
MAITRE = {k: v for k, v in json.loads(_mp.read_text(encoding="utf-8")).items() if not k.startswith("_")} if _mp.exists() else {}


def pour_maitre(t):
    for k, v in MAITRE.items():
        t = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", lambda m: v[0].upper() + v[1:] if m.group(0)[0].isupper() else v,
                   t, flags=re.IGNORECASE)
    return t

out = Path(ENV("SORTIE", str(HERE / "donnees" / "v2"))) / VOICE
(out / "wav").mkdir(parents=True, exist_ok=True)
META, DUREES, ERR, REJ = out / "metadata.csv", out / "durees.tsv", out / "erreurs.tsv", out / "rejets.tsv"
# Les noms de fichiers suivent les numéros de ligne : si corpus_v2.txt est refait (corpus_v2.py), ce qui est déjà
# enregistré ne correspond plus. Empreinte gardée au premier lancement, vérifiée ensuite.
import hashlib  # noqa: E402
EMPREINTE = hashlib.sha1((HERE / "corpus_v2.txt").read_bytes()).hexdigest()
_emp = out / "corpus_v2.sha1"
if _emp.exists() and _emp.read_text().strip() != EMPREINTE:
    sys.exit(f"corpus_v2.txt a changé depuis les premiers enregistrements de {out} : vider ce dossier (ou SORTIE=…) "
             "avant de relancer.")
_emp.write_text(EMPREINTE + "\n")
PRISES = out / "prises.tsv"          # chaque prise : ligne, source, lettres, gardable, raison, s d'audio, s de Pocket, s de Whisper


def lignes_de(p):
    return p.read_text(encoding="utf-8").splitlines() if p.exists() else []


def ajoute(p, ligne):
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(ligne + "\n")


def minutes_gardees():
    """Parole gardée par toutes les parts de la voix (secondes)."""
    return sum(float(l.split("\t")[1]) for l in lignes_de(DUREES) if "\t" in l)


# ---------------------------------------------------------------- durée estimée et parole mesurée
from piper.phonemize_espeak import EspeakPhonemizer  # noqa: E402
ESPEAK = EspeakPhonemizer()
PONCT = set(",.!?…;:«»—\"()-")


def estimation(texte):
    ph = "".join("".join(x) for x in ESPEAK.phonemize("fr", texte))
    sons = sum(1 for c in ph if c not in " ˈˌ-\u0303ː" and c not in PONCT)
    pauses = sum(1 for c in ph if c in ",.!?…;:—")
    return max(0.5, ET["a"] * sons + ET["b"] * pauses + ET["c"])


def parole(x, sr):
    """Durée sans les silences de début et de fin (même mesure que l'étalonnage de corpus_v2.py)."""
    import numpy as np
    win = int(sr * 0.01)
    e = np.sqrt((x[: len(x) // win * win].reshape(-1, win).astype(float) ** 2).mean(1))
    idx = np.where(e > e.max() * 0.03)[0] if len(e) else []
    return (idx[-1] - idx[0] + 1) * win / sr if len(idx) else 0.0


def juge(i, hyp, x, sr):
    """(gardable, lettres fausses, raison du rejet ou « »)."""
    e = cer(ref[i - 1], hyp)
    if i in TIC:
        e = min(e, cer(TIC[i], hyp))
    if e > SEUIL:
        return False, e, f"lettres {e:.2f}"
    if STRICT:
        for c in STRICTS.get(i, []):
            ok, vu = mot_entendu(c["mot_ref"] or c["mot"], c["cibles"], hyp)
            if not ok:
                return False, e, f"mot {c['mot_ref'] or c['mot']} -> {vu or '(absent)'}"
    d, est = parole(x, sr), estimation(dit[i - 1])
    if d > DUREE_MAX * est:
        return False, e, f"durée {d:.1f} s pour {est:.1f} estimées"
    return True, e, ""


# ---------------------------------------------------------------- modèles
import numpy as np  # noqa: E402
import scipy.io.wavfile  # noqa: E402
import scipy.signal  # noqa: E402
import torch  # noqa: E402
from pocket_tts import TTSModel  # noqa: E402
from transformers import pipeline  # noqa: E402

model = TTSModel.load_model(language="french", quantize=False)
prompt = VOICE
if re.fullmatch(r"fr-\d\d", VOICE):            # voix françaises CML-TTS (CC BY 4.0) : enregistrement, clonage requis
    ids = json.loads((ROOT / "tts-server" / "voix_cml_fr.json").read_text(encoding="utf-8"))["ids"]
    prompt = f"hf://kyutai/tts-voices/cml-tts/fr/{ids[int(VOICE[3:]) - 1]}_enhanced.wav"
state = model.get_state_for_audio_prompt(prompt)
# WHISPER=cuda : Whisper sur la carte graphique (demande un environnement avec torch CUDA, transformers et pocket-tts ;
# pas essayé : celui de tts-server/ n'a que torch CPU, celui d'entraînement n'a ni transformers ni pocket-tts).
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device=ENV("WHISPER", "cpu"))
torch.set_num_threads(THREADS)                  # pocket_tts se met à 1 fil à l'import ; Whisper en veut plus
SR = model.sample_rate
G = gcd(SR, 16000)


def ecoute(x, sr):
    if sr != 16000:
        g = gcd(sr, 16000)
        x = scipy.signal.resample_poly(x, 16000 // g, sr // g)
    return asr({"raw": x.astype(np.float32), "sampling_rate": 16000},
               generate_kwargs={"language": "french", "task": "transcribe"})["text"].strip()


def ecrit(p, x, sr):
    scipy.io.wavfile.write(p, sr, (np.clip(x, -1, 1) * 32767).astype(np.int16))


# audio v1 de la même voix, par texte exact (Charles et Estelle remplacés : fr-07 et fr-08 n'en ont pas)
V1 = {}
for l in lignes_de(HERE / "donnees" / VOICE / "metadata.csv"):
    if "|" in l:
        w, t = l.split("|", 1)
        V1.setdefault(t, HERE / "donnees" / VOICE / "wav" / w)

faits = {l.split("|")[0][:-4] for l in lignes_de(META)} | {l.split("\t")[0] for l in lignes_de(REJ)}
ordre = [i for i in range(1, len(dit) + 1) if i >= DEBUT and (i - 1) % NPART == PART and (not LIGNES or i in LIGNES)]
if LIMITE:
    ordre = ordre[:LIMITE]
t0, n_gen, n_v1, n_rej, prises = time.time(), 0, 0, 0, 0
for k, i in enumerate(ordre):
    name = f"{VOICE}_{i:04d}"
    if name in faits:
        continue
    total = minutes_gardees()
    if total >= CIBLE_S:
        print(f"{total / 60:.1f} min gardées : la voix a sa cible.", flush=True)
        break
    a, cpu = time.time(), time.process_time()
    best = None                         # (gardable, -e, e, x, sr, hyp, raison, source, transcription déjà vue)
    # 1. la prise v1, si le texte est le même
    if dit[i - 1] in V1 and V1[dit[i - 1]].exists():
        sr1, x1 = scipy.io.wavfile.read(V1[dit[i - 1]])
        x1 = x1.astype(np.float32) / 32768
        b = time.time()
        hyp = ecoute(x1, sr1)
        ok, e, raison = juge(i, hyp, x1, sr1)
        ajoute(PRISES, f"{name}\tv1\t{e:.3f}\t{int(ok)}\t{raison}\t{len(x1) / sr1:.2f}\t0\t{time.time() - b:.2f}\t{hyp}")
        best = (ok, -e, e, x1, sr1, hyp, raison, "v1", False)
    # 2. sinon, jusqu'à ESSAIS prises de Pocket
    texte = pour_maitre(TIC[i] if (LIRE_TIC == "jeu" and i in TIC) else dit[i - 1])
    essai, entendus = 0, set()
    # Arrêt : prise gardable assez juste (BON), ou gardable et Whisper a déjà écrit exactement ce texte pour une autre
    # prise (l'écart vient alors de son orthographe d'un nom, pas de la voix : un nouveau tirage n'y change rien).
    while essai < ESSAIS and not (best and best[0] and (best[2] <= BON or best[7] == "v1" or best[8])):
        b = time.time()
        x = model.generate_audio(state, texte).numpy().astype(np.float32)
        c = time.time()
        hyp = ecoute(x, SR)
        ok, e, raison = juge(i, hyp, x, SR)
        ajoute(PRISES, f"{name}\t{essai + 1}\t{e:.3f}\t{int(ok)}\t{raison}\t{len(x) / SR:.2f}\t{c - b:.2f}"
                       f"\t{time.time() - c:.2f}\t{hyp}")
        essai += 1
        prises += 1
        cle = lettres(hyp)              # même texte à la ponctuation et aux majuscules près
        deja = cle in entendus
        entendus.add(cle)
        if best is None or (ok, -e) > best[:2]:
            best = (ok, -e, e, x, SR, hyp, raison, f"prise {essai}", deja)
        elif best[0] and deja:
            best = best[:8] + (True,)
    ok, _, e, x, sr, hyp, raison, source, _ = best
    if ok:
        if source == "v1":
            shutil.copyfile(V1[dit[i - 1]], out / "wav" / (name + ".wav"))
            n_v1 += 1
        else:
            ecrit(out / "wav" / (name + ".wav"), x, sr)
            n_gen += 1
        ajoute(META, f"{name}.wav|{dit[i - 1]}")
        ajoute(DUREES, f"{name}\t{parole(x, sr):.2f}")
        ajoute(ERR, f"{name}\t{e:.3f}\t{source}\t{essai}\t{hyp}")
    else:
        (out / "rejets").mkdir(exist_ok=True)
        ecrit(out / "rejets" / (name + ".wav"), x, sr)
        ajoute(REJ, f"{name}\t{raison}\t{essai}\t{hyp}")
        n_rej += 1
    part = "réserve" if i >= RESERVE else "principal"
    print(f"[{i}/{len(dit)} {part}] {'gardée' if ok else 'REJETÉE'} ({source}, {essai} prise(s), lettres {e:.2f}"
          f"{', ' + raison if raison else ''}) {time.time() - a:.1f} s (cpu {time.process_time() - cpu:.1f} s) | {total / 60:.1f} min gardées | "
          f"{n_gen} générées, {n_v1} v1, {n_rej} rejetées, {time.time() - t0:.0f} s", flush=True)
print("FIN", n_gen + n_v1, f"({n_gen} générées, {n_v1} reprises de v1, {n_rej} rejetées, {prises} prises, "
      f"{time.time() - t0:.0f} s, {minutes_gardees() / 60:.1f} min gardées)", flush=True)
