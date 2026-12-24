"""Étape 1 du plan v2 (« Mesurer d'abord la voix maître sur ces mots ») : Pocket TTS lit un échantillon du corpus v2
choisi pour les sons faibles, Whisper small transcrit, et on regarde, voix par voix, ce que la voix maître rate déjà
(l'élève l'apprendrait). Une seule prise par phrase : c'est le taux de réussite d'un tirage.

    tts-server/.venv/Scripts/python.exe entrainement-voix/mesurer_maitre.py <part> <nparts> [threads]   (processus)
    tts-server/.venv/Scripts/python.exe entrainement-voix/mesurer_maitre.py bilan

Reprend là où il s'est arrêté. Sortie hors dépôt (textes du jeu) : tts-server/cache/voix-v2-mesure/
(mesure_<part>.jsonl, wav/<voix>/<n>.wav pour réécouter, bilan.json). Mettre HF_HUB_OFFLINE=1 : tout est en cache.
"""
import json
import os
import re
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
from controle_v2 import cer, compte_mot, interjection_entendue, mot_entendu, lettres  # noqa: E402

OUT = ROOT / "tts-server/cache/voix-v2-mesure"
# Voix v2, dans l'ordre des numéros du modèle : Charles (1) -> fr-07, Estelle (11) -> fr-08.
VOIX_V2 = ["javert", "fr-07", "fr-35", "fr-11", "fr-10", "fr-29", "fr-23", "fr-26", "fr-32", "fr-20", "fr-21", "fr-08"]
VOIX = os.environ.get("VOIX", " ".join(VOIX_V2)).split()

GROUPES = ["kl", "bl", "pl", "ɡl", "fl", "kʁ", "bʁ", "pʁ", "ɑ̃b", "ɑ̃p", "ɔ̃b", "ɔ̃p", "ɛ̃p", "ɛ̃b"]
FAMILLE = {"kl": "cl", "bl": "bl", "pl": "pl", "ɡl": "gl", "fl": "fl", "kʁ": "cr", "bʁ": "br", "pʁ": "pr",
           "ɑ̃b": "mb/nb", "ɑ̃p": "mp", "ɔ̃b": "mb/nb", "ɔ̃p": "mp", "ɛ̃p": "mp", "ɛ̃b": "mb/nb"}
IMPOSES = r"\b(?:boucli|panopli|clics?\b|[lds]?'?ombr|sables?\b|r[eè]gles?\b|tables?\b|cercles?\b|gloire|glac|trembl|cimeti|clairi)"
PETITS = ["les", "aux", "ses", "est", "ces", "cet", "toi", "leur"]


def echantillon():
    """Phrases mesurées (toujours les mêmes, dans l'ordre du corpus) : [{n, cat, texte, ref, cibles…}]."""
    dit = (HERE / "corpus_v2.txt").read_text(encoding="utf-8").splitlines()
    ref = (HERE / "corpus_v2_ref.txt").read_text(encoding="utf-8").splitlines()
    cov = json.loads((HERE / "corpus_v2_couverture.json").read_text(encoding="utf-8"))
    cibles = {e["ligne"]: [{**c, "mot_ref": c["mot_ref"] or c["mot"]} for c in e["cibles"]] for e in cov["cibles_par_phrase"]}
    tic = {e["ligne"]: e["ref_tic"] for e in cov["refs_avec_tic"]}
    pris, E = set(), []

    def ajoute(i, cat, **kw):
        if i in pris and cat not in ("tic-ref",):
            return False
        pris.add(i)
        E.append({"n": len(E), "ligne": i, "cat": cat, "texte": dit[i - 1], "ref": ref[i - 1], **kw})
        return True

    court = lambda i: len(dit[i - 1]) <= 110 and i not in tic                                   # noqa: E731
    # A. sons faibles (cibles « strict ») : 2 phrases par groupe, mots ratés à l'écoute d'abord
    for g in GROUPES:
        lignes = [i for i, cs in cibles.items() if court(i) and any(g in c["cibles"] and c["strict"] for c in cs)]
        lignes.sort(key=lambda i: (not any(re.search(IMPOSES, c["mot_ref"].lower()) for c in cibles[i]
                                          if g in c["cibles"] and c["strict"]), i))
        k = 0
        for i in lignes:
            if k == 2:
                break
            if ajoute(i, "son", groupe=g, cibles=[c for c in cibles[i] if c["strict"]]):
                k += 1
    # B. noms ratés par v1 (pas « strict » : Whisper ne les connaît pas tous)
    for nom, motif in (("Ecaflip", r"[eé]caflip"), ("Claymore", r"claymore"), ("Blanquette", r"blanquette")):
        i = next(i for i, cs in cibles.items() if court(i) and any(re.search(motif, c["mot_ref"].lower()) for c in cs)
                 and not re.search(r"\b(?:[Yy]eu|cheu|chette|chouv)", dit[i - 1]))     # pas le parler déformé
        ajoute(i, "nom", cibles=[c for c in cibles[i] if re.search(motif, c["mot_ref"].lower())])
    # C. interjections écrites (Râh, hic, Ouâ, Heum, Pfeuh) : 2 de chaque
    for nom in ("Râh", "hic", "Ouâ", "Heum", "Pfeuh"):
        k = 0
        for i, t in enumerate(dit, 1):
            if k < 2 and re.search(r"(?<!\w)" + nom + r"(?!\w)", t) and ajoute(i, "interjection", interjection=nom):
                k += 1
    # D. petits mots, E. schwa de « ne », F. z entre voyelles : 3 à 4 phrases courtes
    k = 0
    for i, t in enumerate(ref, 1):
        mots = [m for m in PETITS if compte_mot(m, t)]
        if k < 4 and len(mots) >= 2 and len(t) <= 90 and i > 289 and ajoute(i, "petits mots", mots=mots):
            k += 1
    k = 0
    for i, t in enumerate(ref, 1):
        if k < 3 and compte_mot("ne", t) and len(t) <= 90 and i > 289 and ajoute(i, "schwa", mots=["ne"]):
            k += 1
    k = 0
    for i, t in enumerate(ref, 1):
        z = [w for w in re.findall(r"\w+", t) if len(w) >= 6 and re.search(r"[aeiouyéèêâîô]s[aeiouyéèêâîô]|z", w.lower())]
        if k < 3 and z and len(t) <= 90 and i > 289 and ajoute(i, "z", cibles=[{"mot_ref": z[0], "cibles": []}]):
            k += 1
    # G. tic r -> w : le texte envoyé (réécrit pour espeak), puis le texte de référence lu tel quel
    for i in sorted(tic)[:2]:
        ajoute(i, "tic", ref_tic=tic[i])
        E.append({**E[-1], "n": len(E), "cat": "tic-ref", "texte": ref[i - 1]})
    # H. les mêmes, le tic lu tel qu'écrit dans le jeu (« wepwésentant ») : ajoutées en fin pour garder les numéros
    for e in [e for e in E if e["cat"] == "tic"]:
        E.append({**e, "n": len(E), "cat": "tic-jeu", "texte": e["ref_tic"]})
    # I. les interjections lues dans leur graphie d'origine (« Rah », « hips », « Waa », « Hum », « Pfff ») : la graphie
    #    du dictionnaire est faite pour espeak, Pocket la lit peut-être mal (« Pfeuh » -> « peu-feu »)
    for e in [e for e in E if e["cat"] == "interjection"]:
        E.append({**e, "n": len(E), "cat": "interjection-ref", "texte": e["ref"]})
    return E


def juge(e, hyp):
    r = {"cer": round(cer(e["ref"], hyp), 3)}
    if e["cat"] in ("son", "nom", "z"):
        r["mots"] = [{"mot": c["mot_ref"], "sons": c["cibles"], **dict(zip(("ok", "entendu"), mot_entendu(c["mot_ref"], c["cibles"], hyp)))}
                     for c in e["cibles"]]
    elif e["cat"] in ("interjection", "interjection-ref"):
        r["ok"] = interjection_entendue(e["interjection"], hyp)
    elif e["cat"] in ("petits mots", "schwa"):
        r["mots"] = [{"mot": m, "ok": compte_mot(m, hyp) >= compte_mot(m, e["ref"])} for m in e["mots"]]
    elif e["cat"] in ("tic", "tic-ref", "tic-jeu"):
        r["cer_tic"] = round(cer(e["ref_tic"], hyp), 3)
    return r


def mesurer(part, npart, threads):
    import numpy as np
    import scipy.io.wavfile
    import scipy.signal
    import torch
    from pocket_tts import TTSModel
    from transformers import pipeline
    E = echantillon()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "echantillon.json").write_text(json.dumps(E, ensure_ascii=False, indent=1), encoding="utf-8")
    f = OUT / f"mesure_{part}.jsonl"
    fait = {(j["voix"], j["n"]) for g in OUT.glob("mesure_*.jsonl")                 # toutes parts : nparts peut changer
            for j in map(json.loads, g.read_text(encoding="utf-8").splitlines())}
    model = TTSModel.load_model(language="french", quantize=False)
    asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
    torch.set_num_threads(threads)                      # pocket_tts se met à 1 fil : Whisper en profite
    sr = model.sample_rate
    g = gcd(sr, 16000)
    ids = json.loads((ROOT / "tts-server/voix_cml_fr.json").read_text(encoding="utf-8"))["ids"]
    t0, k = time.time(), 0
    for v in VOIX[part::npart]:
        prompt = f"hf://kyutai/tts-voices/cml-tts/fr/{ids[int(v[3:]) - 1]}_enhanced.wav" if v.startswith("fr-") else v
        state = model.get_state_for_audio_prompt(prompt)
        (OUT / "wav" / v).mkdir(parents=True, exist_ok=True)
        for e in E:
            if (v, e["n"]) in fait:
                continue
            # TIC_VOIX : les phrases à tic (longues) seulement pour ces voix, si donné (mesure plus courte)
            if e["cat"].startswith("tic") and os.environ.get("TIC_VOIX") and v not in os.environ["TIC_VOIX"].split():
                continue
            # CATS : seulement ces catégories (« son,nom,interjection »), pour une mesure plus courte
            if os.environ.get("CATS") and e["cat"] not in os.environ["CATS"].split(","):
                continue
            a = time.time()
            x = model.generate_audio(state, e["texte"]).numpy().astype(np.float32)
            b = time.time()
            hyp = asr({"raw": scipy.signal.resample_poly(x, 16000 // g, sr // g).astype(np.float32), "sampling_rate": 16000},
                      generate_kwargs={"language": "french", "task": "transcribe"})["text"].strip()
            c = time.time()
            scipy.io.wavfile.write(OUT / "wav" / v / f"{e['n']:03d}.wav", sr, (np.clip(x, -1, 1) * 32767).astype(np.int16))
            j = {"voix": v, "n": e["n"], "cat": e["cat"], "entendu": hyp, "duree": round(len(x) / sr, 2),
                 "t_tts": round(b - a, 2), "t_whisper": round(c - b, 2), **juge(e, hyp)}
            with f.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(j, ensure_ascii=False) + "\n")
            k += 1
            print(f"{v} {e['n']:3d} {e['cat']:12s} cer {j['cer']:.2f}  ({k} prises, {time.time() - t0:.0f} s)", flush=True)
    print("FIN", k)


def bilan():
    E = {e["n"]: e for e in json.loads((OUT / "echantillon.json").read_text(encoding="utf-8"))}
    R = [json.loads(l) for f in sorted(OUT.glob("mesure_*.jsonl")) for l in f.read_text(encoding="utf-8").splitlines()]
    from collections import defaultdict
    par = defaultdict(lambda: defaultdict(lambda: [0, 0]))       # voix -> clé -> [ok, total]
    rates = defaultdict(list)                                    # voix -> mots ratés
    temps = defaultdict(list)
    for r in R:
        e, v = E[r["n"]], r["voix"]
        r.update(juge(e, r["entendu"]))                         # rejugé : les critères de controle_v2 peuvent changer
        temps[v].append((r["duree"], r["t_tts"], r["t_whisper"]))
        if r["cat"] in ("son", "nom", "z"):
            for m in r["mots"]:
                fams = sorted({FAMILLE.get(s, s) for s in m["sons"]}) or ["z"]
                for fam in (fams if r["cat"] != "nom" else ["noms (Ecaflip, Claymore, Blanquette)"]):
                    par[v][fam][0] += m["ok"]
                    par[v][fam][1] += 1
                if not m["ok"]:
                    rates[v].append(f"{m['mot']} -> {m['entendu']}")
        elif r["cat"] in ("interjection", "interjection-ref"):
            key = e["interjection"] + (" (graphie d'origine)" if r["cat"] == "interjection-ref" else "")
            par[v][key][0] += r["ok"]
            par[v][key][1] += 1
            if not r["ok"]:
                rates[v].append(f"{key} -> « {r['entendu'][:40]} »")
        elif r["cat"] in ("petits mots", "schwa"):
            for m in r["mots"]:
                par[v][r["cat"]][0] += m["ok"]
                par[v][r["cat"]][1] += 1
                if not m["ok"]:
                    rates[v].append(f"{m['mot']} absent : « {r['entendu'][:60]} »")
        elif r["cat"] in ("tic", "tic-ref", "tic-jeu"):
            par[v][r["cat"] + " (lettres justes)"][0] += 1 - r["cer"]
            par[v][r["cat"] + " (lettres justes)"][1] += 1
    cles = sorted({k for v in par for k in par[v]})
    out = {"voix": {}, "cles": cles}
    for v in VOIX_V2 + sorted(set(par) - set(VOIX_V2)):       # puis les voix candidates (fr-19, fr-06…)
        if v not in par:
            continue
        d = {k: f"{par[v][k][0]:.0f}/{par[v][k][1]}" if "lettres" not in k else round(par[v][k][0] / par[v][k][1], 3)
             for k in cles if par[v][k][1]}
        sons = [k for k in cles if "/" in str(d.get(k, "")) and k not in ("petits mots", "schwa")]
        ok = sum(par[v][k][0] for k in sons)
        tot = sum(par[v][k][1] for k in sons)
        t = temps[v]
        out["voix"][v] = {"cibles_entendues": f"{ok}/{tot}", "detail": d, "rates": rates[v],
                          "s_audio": round(sum(x[0] for x in t) / len(t), 2), "s_tts": round(sum(x[1] for x in t) / len(t), 2),
                          "s_whisper": round(sum(x[2] for x in t) / len(t), 2)}
    (OUT / "bilan.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for v, d in out["voix"].items():
        print(f"{v:7s} {d['cibles_entendues']:>7s}  " + "  ".join(f"{k}={x}" for k, x in d["detail"].items()))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "bilan":
        bilan()
    elif sys.argv[1] == "echantillon":
        for e in echantillon():
            print(e["n"], e["cat"], e.get("groupe") or e.get("interjection") or "", "|", e["texte"])
    else:
        mesurer(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 2)
