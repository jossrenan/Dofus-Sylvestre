"""Nettoyage et rattrapage des enregistrements v2 (docs/etude-voix-2026-12-25.md, pistes 4 et 9), avant l'assemblage.

    tts-server/.venv/Scripts/python.exe entrainement-voix/nettoyer_v2.py [voix …] [--sans-audio] [--exemples DOSSIER]

Lit donnees/v2/<voix>/ (LECTURE SEULE : la génération y écrit encore) et écrit des copies dans
donnees/groupe-v2-propre/<voix>/ : wav/ (copies nettoyées, 24 kHz comme la source), metadata.csv (« fichier.wav|texte »,
texte du corpus lu par la voix, déjà passé par prononcer()), decisions.tsv (une ligne par prise jugée), stats.json
(avant/après). Reprenable et idempotent : un wav déjà écrit avec les mêmes réglages et le même gain n'est pas refait ;
relancé pendant la génération, il ne prend que les prises déjà terminées (lignes présentes dans metadata.csv ou
rejets.tsv) et ajoute les nouvelles.

1. Rattrapage, par les SONS de la page (sons_page_textes.js : prononcer, piper-phonemize wasm, retoucherSons), pour
   le texte attendu (corpus_v2_ref.txt, ou le tic écrit dans le jeu, le meilleur des deux) et pour ce que Whisper a
   entendu ; interjections retirées des deux côtés (comme cer() de controle_v2.py) :
   - prise rejetée (rejets/) rattrapée si sons faux <= RATTRAPE (8 %) et aucun groupe visé perdu
     (corpus_v2_couverture.json : « cl » d'Ecaflip, « mb » d'ombre…), jamais une prise rejetée pour sa durée ;
   - prise gardée écartée si sons faux > ECARTE (15 %) et au moins ECARTE_MIN (3) sons faux, ou un groupe visé perdu.
     ECARTE_MIN : sur une réplique courte (« pleine de promesses » entendu « Plein de promesses », 2 sons sur 12), deux
     sons suffisent à passer 15 %, et c'est le plus souvent l'orthographe de Whisper, pas la voix.
   Groupe perdu : dans l'alignement des sons attendus et entendus, un son du groupe est effacé ou remplacé.
2. Nettoyage de l'audio (seuils de la page : parole = énergie sur 10 ms > 3 % du maximum, comme resserrer) :
   - tête : tout ce qui précède la parole au-delà de TETE_MS (80 ms) mis à zéro (fondu de 10 ms) ; la parole
     commence au seuil de 3 %, ou plus tôt si une consonne douce (s, f, ch : énergie > -50 dB du maximum et centre
     du spectre > 2,5 kHz) la précède ; on garde alors 30 ms avant elle. Mesuré : ces consonnes passent sous le
     seuil de 3 % au plus 90 à 120 ms avant (p99 20 à 80 ms) ; le souffle d'inspiration a un centre vers 1,3 kHz.
   - tête trop courte (< TETE_MIN_MS, 150 ms : fr-07 commence 20 % de ses prises sans aucun silence) : du silence
     est ajouté devant, fondu de 3 ms si la première trame est déjà forte (pas de clic) ;
   - fin : au-delà de FIN_MS (200 ms) après la dernière parole (consonne douce comprise), mis à zéro ;
   - pauses internes de plus de PAUSE_MAX_MS (450 ms) ramenées à PAUSE_CIBLE_MS (380 ms) : coupe au milieu,
     fondus de 10 ms de part et d'autre ;
   - gain par voix vers CIBLE_DB (-19 dB, mesure d'egaliser : blocs de 512, énergie > 1e-4), crête <= 0,95 par fichier ;
   - attaque coupée : prise écartée si la parole est déjà là dans les 10 premières ms (> -30 dB du maximum) ET que
     le premier son attendu manque dans ce qu'entend Whisper (fr-07 : 9,3 % de premier son perdu dans ces prises,
     contre 1,5 % quand il y a un silence de tête) ;
   - écrêtage : prise écartée si ECRETE_SUITE (3) échantillons de suite ou plus sont à pleine échelle (onde
     aplatie : l'atténuer ne rend pas la forme) ; 1 ou 2 échantillons qui touchent : seulement atténuée (crête 0,95).
--sans-audio : seulement les décisions et les statistiques. --exemples DOSSIER : 10 avant/après par voix et
10 prises rattrapées (wav « avant puis après » et liste).
"""
import ctypes
import hashlib
import json
import os
import random
import re
import subprocess
import sys
from pathlib import Path

ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)   # priorité basse
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np  # noqa: E402
import scipy.io.wavfile as W  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from controle_v2 import sans_interjections  # noqa: E402

V2 = HERE / "donnees" / "v2"
OUT = HERE / "donnees" / "groupe-v2-propre"
RATTRAPE, ECARTE, ECARTE_MIN = 0.08, 0.15, 3
TETE_MS, TETE_MIN_MS, FIN_MS = 80, 150, 200
PAUSE_MAX_MS, PAUSE_CIBLE_MS, FONDU_MS = 450, 380, 10
CIBLE_DB, CRETE, ECRETE_SUITE = -19.0, 0.95, 3
REGLAGES = f"v1 {RATTRAPE} {ECARTE} {ECARTE_MIN} {TETE_MS} {TETE_MIN_MS} {FIN_MS} {PAUSE_MAX_MS} {PAUSE_CIBLE_MS} {FONDU_MS} {CIBLE_DB} {CRETE} {ECRETE_SUITE}"


# ------------------------------------------------------------------ lecture des fichiers de la génération
def lignes_tsv(p, voix):
    """Lignes d'un .tsv de la génération ; une transcription de Whisper avec un saut de ligne est recollée."""
    if not p.exists():
        return []
    out = []
    for l in p.read_text(encoding="utf-8").splitlines():
        if l.startswith(voix + "_") or not out:
            out.append(l)
        else:
            out[-1] += " " + l
    return [l.split("\t") for l in out]


def corpus_de(voix):
    """Texte lu par la voix (corpus de son empreinte : la voix garde la version qu'elle a commencée)."""
    emp = (V2 / voix / "corpus_v2.sha1").read_text().strip()
    for c in [HERE / "corpus_v2.txt", HERE / "corpus_v2_avant-25-12.txt", HERE / "corpus_v2_versions" / (emp + ".txt")]:
        if c.exists() and hashlib.sha1(c.read_bytes()).hexdigest() == emp:
            return c.read_text(encoding="utf-8").splitlines()
    sys.exit(f"{voix} : aucun corpus ne correspond à l'empreinte {emp}")


REF = (HERE / "corpus_v2_ref.txt").read_text(encoding="utf-8").splitlines()
COV = json.loads((HERE / "corpus_v2_couverture.json").read_text(encoding="utf-8"))
TIC = {e["ligne"]: e["ref_tic"] for e in COV["refs_avec_tic"]}
CIBLES = {e["ligne"]: [c for c in e["cibles"]] for e in COV["cibles_par_phrase"]}


# ------------------------------------------------------------------ sons de la page
CACHE = OUT / "_sons_cache.json"
_SONS = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}


def sons_de(textes):
    manque = sorted({t for t in textes if t not in _SONS})
    for k in range(0, len(manque), 400):           # un processus node par lot de 400 : mémoire bornée
        lot = manque[k:k + 400]
        e, s = OUT / "_lot_entree.json", OUT / "_lot_sortie.json"
        e.write_text(json.dumps(lot, ensure_ascii=False), encoding="utf-8")
        subprocess.run(["node", str(HERE / "sons_page_textes.js"), str(e), str(s)], check=True, capture_output=True)
        for t, ph in zip(lot, json.loads(s.read_text(encoding="utf-8"))):
            if ph is not None:
                _SONS[t] = ph
        e.unlink(); s.unlink()
        tmp = CACHE.with_suffix(".tmp")
        tmp.write_text(json.dumps(_SONS, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, CACHE)
        print(f"  sons : {min(k + 400, len(manque))}/{len(manque)} textes", flush=True)


ANGLAIS = str.maketrans({"ɹ": "ʁ", "ɒ": "ɔ", "ɪ": "i", "ʊ": "u", "æ": "a", "ʌ": "œ", "ɜ": "œ", "ɐ": "a", "θ": "t", "ð": "d", "h": ""})


def jetons(ph):
    """Sons -> liste de sons (accents, blancs, ponctuation et marques de liaison retirés ; ̃ et ː collés)."""
    ph = re.sub(r"[ˈˌ\s\-.,;:!?…«»\"'()—_ʲ]", "", ph)
    # Un nom mal écrit par Whisper (« Ratrosk ») fait basculer l'outil sur ses règles anglaises : ces sons sont
    # ramenés au son français le plus proche, sinon la prise serait jugée fausse pour l'orthographe de Whisper.
    ph = ph.translate(ANGLAIS).replace("ː", "")
    out = []
    for c in ph:
        if c == "\u0303" and out:
            out[-1] += c
        else:
            out.append(c)
    return out


def aligne(a, b):
    """Levenshtein sur listes ; renvoie (distance, correspondance : pour chaque i de a, l'indice de b égal ou None)."""
    n, m = len(a), len(b)
    D = [list(range(m + 1))] + [[i] + [0] * m for i in range(1, n + 1)]
    for i in range(1, n + 1):
        ai, Di, Dp = a[i - 1], D[i], D[i - 1]
        for j in range(1, m + 1):
            Di[j] = min(Dp[j] + 1, Di[j - 1] + 1, Dp[j - 1] + (ai != b[j - 1]))
    corr, i, j = [None] * n, n, m
    while i > 0 and j > 0:
        if D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            corr[i - 1] = j - 1 if a[i - 1] == b[j - 1] else None
            i, j = i - 1, j - 1
        elif D[i][j] == D[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return D[n][m], corr


def groupes_perdus(ref_j, corr, cibles):
    """Groupes visés (« kl », « ɔ̃b »…) dont un son, dans le texte attendu, n'est pas retrouvé tel quel."""
    perdus = []
    for g in sorted({s for c in cibles for s in c["cibles"]}):
        gj = jetons(g)
        for p in range(len(ref_j) - len(gj) + 1):
            if ref_j[p:p + len(gj)] == gj and any(corr[p + q] is None for q in range(len(gj))):
                perdus.append(g)
                break
    return perdus


def juge_sons(i, hyp):
    """(sons faux, groupes perdus, nombre de sons faux, premier son perdu) pour la ligne i (1…) entendue « hyp » ;
    le meilleur des textes de référence."""
    best = None
    for r in [REF[i - 1]] + ([TIC[i]] if i in TIC else []):
        rj, hj = jetons(_SONS.get(sans_interjections(r), "")), jetons(_SONS.get(sans_interjections(hyp), ""))
        if not rj:
            continue
        d, corr = aligne(rj, hj)
        e = d / len(rj)
        if best is None or e < best[0]:
            best = (e, groupes_perdus(rj, corr, CIBLES.get(i, [])), d, corr[0] is None)
    return best if best else (1.0, [], 99, False)


# ------------------------------------------------------------------ audio
def trames(x, sr):
    win = sr // 100
    n = len(x) // win
    F = x[:n * win].reshape(n, win)
    e = np.sqrt((F ** 2).mean(1) + 1e-14)
    S = np.abs(np.fft.rfft(F * np.hanning(win), axis=1)) ** 2
    cen = (S * np.fft.rfftfreq(win, 1 / sr)).sum(1) / (S.sum(1) + 1e-20)
    return win, e, cen


def niveau_db(x):
    """Volume des passages parlés, comme egaliser() de la page (blocs de 512, énergie > 1e-4)."""
    nb = len(x) // 512
    b = (x[:nb * 512].reshape(nb, 512) ** 2).mean(1)
    b = b[b > 1e-4]
    return float(10 * np.log10(b.mean())) if len(b) else -99.0


def mesure(x, sr):
    """Mesures d'une prise (mêmes définitions avant et après le nettoyage)."""
    win, e, cen = trames(x, sr)
    mx = e.max()
    db = 20 * np.log10(e / mx)
    on = np.where(e > mx * 0.03)[0]
    a, b = int(on[0]), int(on[-1])
    pauses, run = [], 0
    for c in e[a:b + 1] < mx * 0.03:
        if c:
            run += 1
        else:
            if run >= 15:
                pauses.append(run * 10)
            run = 0
    pre = db[:max(0, a - TETE_MS // 10)]
    souffle = int(((pre > -45) & (cen[:len(pre)] < 2500)).sum()) * 10     # souffle audible > 80 ms avant la parole
    return {"duree": len(x) / sr, "tete_ms": a * 10, "fin_ms": (len(e) - 1 - b) * 10, "pauses": pauses,
            "souffle_ms": souffle, "niveau_db": niveau_db(x), "crete": float(np.abs(x).max()), "debut_db": float(db[0])}


def ecretage(raw):
    """Plus longue suite d'échantillons à pleine échelle (int16)."""
    c = np.abs(raw.astype(np.int32)) >= 32700
    if not c.any():
        return 0
    d = np.diff(np.concatenate([[0], c.astype(np.int8), [0]]))
    return int((np.where(d == -1)[0] - np.where(d == 1)[0]).max())


def nettoie(x, sr, gain):
    """Copie nettoyée (sans le gain de crête) et le détail de ce qui a été fait."""
    win, e, cen = trames(x, sr)
    mx = e.max()
    db = 20 * np.log10(e / mx)
    on = np.where(e > mx * 0.03)[0]
    a, b = int(on[0]), int(on[-1])
    f = int(sr * FONDU_MS / 1000)
    y = x.copy()
    fait = {}
    # tête : consonne douce avant le seuil de 3 % ?
    k = a
    while k > 0 and db[k - 1] > -50 and cen[k - 1] > 2500:
        k -= 1
    garde = min(a * win - int(sr * TETE_MS / 1000), k * win - int(sr * 0.03))
    if garde > 0:
        fait["tete_zero_ms"] = round(garde / sr * 1000)
        y[:garde] = 0
        n = min(f, len(y) - garde)
        y[garde:garde + n] *= np.linspace(0, 1, n, endpoint=False)
    # fin : consonne douce après le seuil ?
    k = b
    while k < len(e) - 1 and db[k + 1] > -50 and cen[k + 1] > 2500:
        k += 1
    fin = max((b + 1) * win + int(sr * FIN_MS / 1000), (k + 1) * win + int(sr * 0.03))
    if fin < len(y):
        fait["fin_zero_ms"] = round((len(y) - fin) / sr * 1000)
        n = min(f, fin)
        y[fin - n:fin] *= np.linspace(1, 0, n, endpoint=False)
        y[fin:] = 0
    # pauses internes trop longues : coupe au milieu
    coupes, run, deb = [], 0, 0
    calme = e < mx * 0.03
    for t in range(a, b + 1):
        if calme[t]:
            if run == 0:
                deb = t
            run += 1
        else:
            if run * 10 > PAUSE_MAX_MS:
                s0, s1 = deb * win, t * win
                moitie = int(sr * PAUSE_CIBLE_MS / 2000)
                coupes.append((s0 + moitie, s1 - moitie))
            run = 0
    if coupes:
        fait["pauses_coupees"] = [round((c1 - c0) / sr * 1000) for c0, c1 in coupes]
        parts, prec = [], 0
        for c0, c1 in coupes:
            p = y[prec:c0].copy()
            p[-f:] *= np.linspace(1, 0, f, endpoint=False)
            parts.append(p)
            prec = c1
        p = y[prec:].copy()
        p[:f] *= np.linspace(0, 1, f, endpoint=False)
        parts.append(p)
        y = np.concatenate(parts)
    # tête trop courte : silence ajouté devant
    if a * 10 < TETE_MIN_MS:
        n0 = int(sr * (TETE_MIN_MS - a * 10) / 1000)
        if db[0] > -30:
            n = int(sr * 0.003)
            y[:n] *= np.linspace(0, 1, n, endpoint=False)
            fait["fondu_debut"] = True
        y = np.concatenate([np.zeros(n0, dtype=y.dtype), y])
        fait["tete_ajoutee_ms"] = TETE_MIN_MS - a * 10
    g = min(gain, CRETE / max(1e-9, float(np.abs(y).max())))
    if g < gain - 1e-6:
        fait["gain_limite_db"] = round(20 * np.log10(g / gain), 2)
    fait["gain_db"] = round(20 * np.log10(g), 2)
    return y * g, fait


def lit(p):
    sr, raw = W.read(p)
    return sr, raw, raw.astype(np.float64) / 32768


def ecrit(p, x, sr):
    tmp = p.with_name(p.stem + ".tmp.wav")
    W.write(tmp, sr, (np.clip(x, -1, 32767 / 32768) * 32768).astype(np.int16))
    os.replace(tmp, p)


# ------------------------------------------------------------------ une voix
def voix(v, avec_audio, exemples):
    src = V2 / v
    dest = OUT / v
    (dest / "wav").mkdir(parents=True, exist_ok=True)
    dit = corpus_de(v)
    gardees = {p[0]: p for p in lignes_tsv(src / "erreurs.tsv", v) if len(p) >= 5}    # nom, lettres, source, essais, hyp
    rejetees = {p[0]: p for p in lignes_tsv(src / "rejets.tsv", v) if len(p) >= 4}    # nom, raison, essais, hyp
    meta = {l.split("|")[0][:-4] for l in (src / "metadata.csv").read_text(encoding="utf-8").splitlines() if "|" in l}
    gardees = {k: p for k, p in gardees.items() if k in meta}
    num = lambda nom: int(nom.rsplit("_", 1)[1])
    textes = set()
    for nom, p in list(gardees.items()) + list(rejetees.items()):
        i = num(nom)
        textes |= {sans_interjections(REF[i - 1]), sans_interjections(p[-1])}
        if i in TIC:
            textes.add(sans_interjections(TIC[i]))
    sons_de(textes)

    # décisions
    dec = {}
    for nom, p in gardees.items():
        e, perdus, nf, prem = juge_sons(num(nom), p[4])
        d = "écarter" if ((e > ECARTE and nf >= ECARTE_MIN) or perdus) else "garder"
        dec[nom] = dict(etat="gardée", raison_v2="", lettres=float(p[1]), sons=e, perdus=perdus, decision=d, hyp=p[4],
                        source="wav", premier_perdu=prem)
    for nom, p in rejetees.items():
        e, perdus, nf, prem = juge_sons(num(nom), p[3])
        duree = p[1].startswith("durée")
        d = "rattraper" if (e <= RATTRAPE and not perdus and not duree) else "rejet"
        lt = re.match(r"lettres ([\d.]+)", p[1])
        dec[nom] = dict(etat="rejetée", raison_v2=p[1], lettres=float(lt.group(1)) if lt else -1, sons=e, perdus=perdus,
                        decision=d, hyp=p[3], source="rejets", premier_perdu=prem)

    # audio : mesure, écrêtage, gain de la voix (médiane des prises gardées par les sons)
    retenus = sorted(n for n, d in dec.items() if d["decision"] in ("garder", "rattraper"))
    avant = {}
    for n in sorted(dec):
        sr, raw, x = lit(src / dec[n]["source"] / (n + ".wav"))
        m = mesure(x, sr)
        m["ecretage"] = ecretage(raw)
        avant[n] = m
        if m["ecretage"] >= ECRETE_SUITE and dec[n]["decision"] in ("garder", "rattraper"):
            dec[n]["decision"] += " -> écarter (écrêtée)"
        elif m["debut_db"] > -30 and dec[n]["premier_perdu"] and dec[n]["decision"] in ("garder", "rattraper"):
            dec[n]["decision"] += " -> écarter (attaque coupée)"
    retenus = [n for n in retenus if "->" not in dec[n]["decision"]]
    niv = float(np.median([avant[n]["niveau_db"] for n in retenus])) if retenus else CIBLE_DB
    gain = 10 ** ((CIBLE_DB - niv) / 20)

    with (dest / "decisions.tsv").open("w", encoding="utf-8", newline="\n") as fo:
        fo.write("prise\tétat v2\traison v2\tlettres\tsons faux\tgroupes perdus\tdécision\tdurée s\tentendu par Whisper\n")
        for n in sorted(dec):
            d = dec[n]
            fo.write(f"{n}\t{d['etat']}\t{d['raison_v2']}\t{d['lettres']:.3f}\t{d['sons']:.3f}\t{' '.join(d['perdus'])}\t"
                     f"{d['decision']}\t{avant[n]['duree']:.2f}\t{d['hyp']}\n")

    apres, details = {}, {}
    sig = hashlib.sha1(f"{REGLAGES} {gain:.4f}".encode()).hexdigest()[:12]
    sigf = dest / "reglages.txt"
    refaire = not sigf.exists() or sigf.read_text().strip() != sig
    if avec_audio:
        if refaire:                      # autres réglages ou autre gain : tout est refait
            for f in (dest / "wav").glob("*.wav"):
                f.unlink()
        for n in retenus:
            o = dest / "wav" / (n + ".wav")
            sr, raw, x = lit(src / dec[n]["source"] / (n + ".wav"))
            y, fait = nettoie(x, sr, gain)
            if not o.exists():
                ecrit(o, y, sr)
            apres[n], details[n] = mesure(y, sr), fait
        for f in (dest / "wav").glob("*.wav"):        # prise écartée depuis (règle changée) : copie retirée
            if f.stem not in set(retenus):
                f.unlink()
        sigf.write_text(sig + "\n")
        with (dest / "metadata.csv").open("w", encoding="utf-8", newline="\n") as fo:
            for n in retenus:
                fo.write(f"{n}.wav|{dit[num(n) - 1]}\n")

    # statistiques
    def resume(ms, noms):
        if not noms:
            return {}
        pz = [p for n in noms for p in ms[n]["pauses"]]
        g = lambda k: np.array([ms[n][k] for n in noms], dtype=float)
        return {"prises": len(noms), "minutes": round(g("duree").sum() / 60, 2),
                "minutes_parole": round(sum(ms[n]["duree"] - (ms[n]["tete_ms"] + ms[n]["fin_ms"]) / 1000 for n in noms) / 60, 2),
                "pauses_150ms_et_plus": len(pz), "pause_mediane_ms": float(np.median(pz)) if pz else 0,
                "pauses_plus_450ms": sum(p > 450 for p in pz),
                "fichiers_pause_plus_450ms_pct": round(100 * np.mean([any(p > 450 for p in ms[n]["pauses"]) for n in noms]), 1),
                "tete_ms_p10_p50_p90": [float(np.percentile(g("tete_ms"), q)) for q in (10, 50, 90)],
                "fin_ms_p50": float(np.median(g("fin_ms"))),
                "souffle_avant_parole_pct": round(100 * np.mean(g("souffle_ms") > 0), 1),
                "niveau_db_p10_p50_p90": [round(float(np.percentile(g("niveau_db"), q)), 1) for q in (10, 50, 90)],
                "crete_p99": round(float(np.percentile(g("crete"), 99)), 3), "crete_plus_095_pct": round(100 * np.mean(g("crete") > 0.951), 1),
                "parole_des_la_1re_trame_pct": round(100 * np.mean(g("debut_db") > -30), 1)}
    cpt = lambda f: [n for n in dec if f(dec[n])]
    minutes = lambda noms: round(sum(avant[n]["duree"] for n in noms) / 60, 2)
    st = {"voix": v, "gain_voix_db": round(20 * np.log10(gain), 2), "niveau_median_avant_db": round(niv, 2),
          "gardees_v2": len(gardees), "rejetees_v2": len(rejetees),
          "rattrapees": len(cpt(lambda d: d["decision"] == "rattraper")),
          "rattrapees_min": minutes(cpt(lambda d: d["decision"] == "rattraper")),
          "ecartees_sons": len(cpt(lambda d: d["etat"] == "gardée" and d["decision"].startswith("écarter"))),
          "ecartees_sons_min": minutes(cpt(lambda d: d["etat"] == "gardée" and d["decision"].startswith("écarter"))),
          "dont_groupe_perdu": len(cpt(lambda d: d["etat"] == "gardée" and d["perdus"])),
          "ecartees_ecretage": len(cpt(lambda d: "écrêtée" in d["decision"])),
          "ecartees_ecretage_min": minutes(cpt(lambda d: "écrêtée" in d["decision"])),
          "ecartees_attaque_coupee": len(cpt(lambda d: "attaque coupée" in d["decision"])),
          "ecartees_attaque_coupee_min": minutes(cpt(lambda d: "attaque coupée" in d["decision"])),
          "retenues": len(retenus), "retenues_min": minutes(retenus),
          "gardees_v2_min": minutes(list(gardees)),
          "avant": resume(avant, [n for n in retenus]), "apres": resume(apres, [n for n in retenus if n in apres]),
          "fichiers_tete_mise_a_zero": sum("tete_zero_ms" in d for d in details.values()),
          "fichiers_tete_ajoutee": sum("tete_ajoutee_ms" in d for d in details.values()),
          "fichiers_pauses_coupees": sum("pauses_coupees" in d for d in details.values()),
          "minutes_de_pause_retirees": round(sum(sum(d.get("pauses_coupees", [])) for d in details.values()) / 60000, 2),
          "fichiers_gain_limite_par_crete": sum("gain_limite_db" in d for d in details.values())}
    (dest / "stats.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: st[k] for k in st if k not in ("avant", "apres")}, ensure_ascii=False), flush=True)
    if avec_audio:
        print("  avant :", json.dumps(st["avant"], ensure_ascii=False), "\n  après :", json.dumps(st["apres"], ensure_ascii=False), flush=True)

    if exemples and avec_audio:
        ex = Path(exemples)
        ex.mkdir(parents=True, exist_ok=True)
        rnd = random.Random(26)
        blanc = lambda sr: np.zeros(int(sr * 0.8))
        choix = []
        pz = [n for n in details if "pauses_coupees" in details[n]]
        so = [n for n in details if avant[n]["souffle_ms"] > 0 and "tete_zero_ms" in details[n]]
        ta = [n for n in details if "tete_ajoutee_ms" in details[n]]
        ot = [n for n in details if n not in set(pz) | set(so) | set(ta)]
        for nom_motif, L, k in (("pause", pz, 4), ("souffle", so, 3), ("tete-ajoutee", ta, 2), ("gain", ot, 10)):
            L = sorted(L)
            for n in rnd.sample(L, min(k, len(L))):
                if len(choix) < 10 and n not in [c[0] for c in choix]:
                    choix.append((n, nom_motif))
        with (ex / f"{v}_liste.tsv").open("w", encoding="utf-8", newline="\n") as fo:
            fo.write("fichier\tmotif\tce qui a été fait\ttexte\n")
            for k, (n, motif) in enumerate(choix, 1):
                sr, raw, x = lit(src / dec[n]["source"] / (n + ".wav"))
                _, y = W.read(dest / "wav" / (n + ".wav"))
                nomf = f"{v}_{k:02d}_{motif}_{n}_avant-puis-apres.wav"
                ecrit(ex / nomf, np.concatenate([x, blanc(sr), y / 32768]), sr)
                fo.write(f"{nomf}\t{motif}\t{json.dumps(details[n], ensure_ascii=False)}\t{dit[num(n) - 1]}\n")
    return dec, dest


def main():
    args = sys.argv[1:]
    avec_audio = "--sans-audio" not in args
    exemples = args[args.index("--exemples") + 1] if "--exemples" in args else None
    liste = [a for a in args if not a.startswith("--") and a != exemples] or sorted(p.name for p in V2.iterdir() if p.is_dir())
    OUT.mkdir(parents=True, exist_ok=True)
    rattrapees = []
    for v in liste:
        print(f"== {v}", flush=True)
        dec, dest = voix(v, avec_audio, exemples)
        rattrapees += [(v, n, d) for n, d in dec.items() if d["decision"] == "rattraper"]
    if exemples and avec_audio and rattrapees:
        ex = Path(exemples)
        rnd = random.Random(9)
        with (ex / "rattrapees_liste.tsv").open("w", encoding="utf-8", newline="\n") as fo:
            fo.write("fichier\tvoix\traison du rejet v2\tlettres\tsons faux\ttexte attendu\tentendu par Whisper\n")
            for k, (v, n, d) in enumerate(sorted(rnd.sample(sorted(rattrapees, key=lambda r: r[1]), min(10, len(rattrapees))), key=lambda r: r[1]), 1):
                nomf = f"rattrapee_{k:02d}_{n}.wav"
                sr, y = W.read(OUT / v / "wav" / (n + ".wav"))
                W.write(ex / nomf, sr, y)
                fo.write(f"{nomf}\t{v}\t{d['raison_v2']}\t{d['lettres']:.3f}\t{d['sons']:.3f}\t{REF[int(n.rsplit('_', 1)[1]) - 1]}\t{d['hyp']}\n")


if __name__ == "__main__":
    main()
