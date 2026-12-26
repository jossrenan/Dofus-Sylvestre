"""Corpus v2 des voix (voir docs/plan-voix-v2.md) : ~1 h 30 de phrases par voix (+ une réserve), choisies pour ce que
le site lit vraiment (des répliques de PNJ) et pour les sons que le modèle v1 rate encore (écoutes Whisper des 5e et
6e passes).

    tts-server/.venv/Scripts/python.exe entrainement-voix/corpus_v2.py

Sorties (texte seulement, rien n'est lu ni entraîné ici) :
- corpus_v2.txt : une phrase par ligne, telle que la voix la recevra (jeu : découpe de la page, forSpeech puis
  prononcer ; lore : prononcer). D'abord les 90 min visées (lore puis jeu), puis la réserve (lore puis jeu), chaque
  partie dans l'ordre du choix (les plus utiles d'abord) : la génération s'arrête quand la voix a 90 min gardées ;
- corpus_v2_ref.txt : la même ligne sans le dictionnaire (forSpeech seul) et avec les mots du tic remis en français
  (« pwince » -> « prince ») : ce que Whisper doit écrire lors du contrôle des enregistrements ;
- corpus_v2_couverture.json : chiffres v1 / v2, sons faibles, noms, mots imposés, phrases écartées, cibles de chaque
  phrase (mot tel qu'envoyé, mot de référence, contrôle strict ou non).

Pourquoi le texte passe par prononcer() : le modèle doit apprendre les graphies que la page lui enverra
(« Dofuss », « Râh », « pwince »…), pas l'orthographe d'Ankama qu'il ne verra jamais.
"""
import collections
import difflib
import heapq
import html
import json
import math
import re
import subprocess
import sys
import tempfile
import unicodedata
import wave
import warnings
from array import array
from pathlib import Path

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DONNEES = HERE / "donnees"                       # hors dépôt : cache des sons et audio v1 pour l'étalonnage
CACHE_PH = DONNEES / "corpus_v2_phonemes.json"
PRONO = ROOT / "tts-server/cache/reprise/prono"

# ---------------------------------------------------------------- réglages
CIBLE_MIN = 90.0        # minutes de parole par voix (voix moyenne des 12, silences de début et de fin retirés)
RESERVE_MIN = 22.5      # réserve rangée après : v1 a perdu 5-11 % au contrôle Whisper, v2 (tic, cibles) perdra plus
PART_LORE = 0.30        # le lore garde ~30 % : le modèle ne doit pas oublier la narration qu'il lit déjà bien
MAX_CAR = 220           # la page coupe les phrases plus longues (splitSentences)
MIN_LETTRES = 8         # « Hu… », « Gni ? » : Pocket y bafouille, Whisper invente, un taux d'erreur sur 3 lettres ne dit rien
TIC_MAX_S = 300         # le tic r -> w : 5 min en tout (0,4 % des répliques du jeu ; à mesurer sur la voix maître d'abord)
TROLL_MAX = 8           # « Moâ », « Toâ » : espeak lit mɔaː (deux syllabes), un lecteur dit « mwa »
BIZARRE_MAX = 10        # parler déformé (zézaiement, nez bouché, r -> l), bégaiement, langue des monstres, listes de noms
GABARIT_MAX = 2         # « X est la Méryde de Y. » : 2 phrases au plus par gabarit
FORCE_MIN = 8           # phrases au moins par mot raté à l'écoute (s'il en reste assez hors bancs)

# Mots ratés à l'écoute Whisper (plan, nouvelles_regles_5.md et _6.md) ou groupes en fin de mot (-ble, -gle, -cle) :
# on impose FORCE_MIN phrases de chacun, cherchés dans le texte de référence, le texte envoyé et le texte brut.
FORCES = {
    "bouclier": r"\bboucli[eé]", "panoplie": r"\bpanopli", "Ecaflip": r"\b[eé]caflip", "clic": r"\bclics?\b",
    "Claymore": r"\bclaymore", "ombre": r"(?<![^\W\d_])(?:[ld]['’])?(?:s|pén)?ombr", "cimetière": r"\bcimeti[eè]re",
    "clairière": r"\bclairi[eè]re", "Blanquette": r"\bblanquette", "sable": r"\bsables?\b", "règle": r"\br[eè]gles?\b",
    "table": r"\btables?\b", "cercle": r"\bcercles?\b", "gloire": r"\bgloire", "glace": r"\bglac", "tremble": r"\btrembl",
    "pwince": r"\bpwinc", "notwe / êtwe / entwe": r"\b(?:notwe|vot we|[êe]twe|entwe)s?\b", "mewci": r"\bm[eè]wci",
    "Ouabite": r"\bouabit|\bwabbit",
}

# ---------------------------------------------------------------- 1. le texte, comme la page le prépare
# forSpeech, splitSentences, toSentences et leurs aides sont pris tels quels dans la page (jamais recopiés à la main :
# la page change), prononcer() dans le dictionnaire du site. Ni l'un ni l'autre n'est modifié ici.
# Comme speakDialogue() avec la narration ignorée (réglage par défaut) : une didascalie au milieu d'une réplique
# (« moussaillon *hic* ! ») est retirée avant le découpage, les didascalies à part sont sautées, les morceaux sans
# lettre ni chiffre aussi. Les didascalies sont gardées à part (n: true), lues seulement avec la voix du narrateur.
JS = r"""
const fs = require("fs"), vm = require("vm");
const [ROOT, inp, out] = process.argv.slice(2);
const h = fs.readFileSync(ROOT + "/prototype-ocr/index.html", "utf8");
const grab = n => { const i = h.indexOf(n); if (i < 0) throw new Error("absent de la page : " + n); let d = 0, j = h.indexOf("{", i); for (let k = j; k < h.length; k++) { if (h[k] == "{") d++; if (h[k] == "}" && --d == 0) return h.slice(i, k + 1); } };
const cst = n => { const i = h.indexOf(n); if (i < 0) throw new Error("absent de la page : " + n); return h.slice(i, h.indexOf(";\n", i) + 1); };
// constante d'une ligne suivie d'un commentaire (« const LIAISON = "…";   // … ») : toute la ligne
const ligne = n => { const i = h.indexOf(n); if (i < 0) throw new Error("absent de la page : " + n); return h.slice(i, h.indexOf("\n", i)); };
const mi = h.match(/withNarr \? text : text\.replace\((\/(?:\\.|[^\/\n])+\/[a-z]*), ""\)/);
if (!mi) throw new Error("speakDialogue : retrait des didascalies introuvable");
const code = ["const UNITS", "const TENS", "const MARK_START"].map(cst).join("\n") + "\n" +
  ["const POINT_SIGLE", "const LIAISON"].map(ligne).join("\n") + "\n" +
  ["function frNumber", "function frOrdinal", "function romain", "function forSpeech", "function splitSentences",
   "function coupeLongue", "function narrationCues", "function isNarrationPara", "function isNarrationLine",
   "function stripMarks", "function asterisquesOCR", "function toSentences"].map(grab).join("\n") +
  "\nthis.INLINE = " + mi[1] + ";";
const ctx = { window: {} }; vm.createContext(ctx);
vm.runInContext(code + "\nthis.forSpeech = forSpeech; this.toSentences = toSentences;", ctx);
const pj = fs.readFileSync(ROOT + "/prototype-ocr/voix/prononciation.js", "utf8");
vm.runInContext(pj, ctx);
const ligneMots = pj.split("\n").find(l => l.includes("const MOTS = {"));
const MOTS = JSON.parse(ligneMots.slice(ligneMots.indexOf("{"), ligneMots.lastIndexOf("}") + 1));
const E = JSON.parse(fs.readFileSync(inp, "utf8"));
const P = t => ctx.window.prononcer(t);
const ok = t => /[\p{L}\d]/u.test(t);
const R = { jeu: [], ecrit: [], lore: [], mots: Object.keys(MOTS), inline: mi[1] };
const repliques = (l, i, dest, avecNarr) => {
  for (const it of ctx.toSentences(l.replace(ctx.INLINE, "")))
    if (!it.narr && ok(it.text)) { const f = ctx.forSpeech(it.text); if (f && ok(f)) dest.push({ l: i, s: it.text, f, d: P(f), n: false }); }
  if (avecNarr) for (const it of ctx.toSentences(l))
    if (it.narr && ok(it.text)) { const f = ctx.forSpeech(it.text); if (f && ok(f)) dest.push({ l: i, s: it.text, f, d: P(f), n: true }); }
};
E.jeu.forEach((l, i) => repliques(l, i, R.jeu, true));
E.ecrit.forEach((l, i) => repliques(l, i, R.ecrit, false));
for (const s of E.lore) R.lore.push({ s, f: s, d: P(s) });      // le lore : prononcer seul (comme la page du lore)
fs.writeFileSync(out, JSON.stringify(R));
"""


def preparer(jeu, ecrit, lore):
    with tempfile.TemporaryDirectory() as td:
        js, inp, out = Path(td, "dire.js"), Path(td, "in.json"), Path(td, "out.json")
        js.write_text(JS, encoding="utf-8")
        inp.write_text(json.dumps({"jeu": jeu, "ecrit": ecrit, "lore": lore}, ensure_ascii=False), encoding="utf-8")
        subprocess.run(["node", str(js), str(ROOT), str(inp), str(out)], check=True)
        return json.loads(out.read_text(encoding="utf-8"))


def propre_lore(s):
    return re.sub(r"\s*:\s*\.$", ".", s)     # « … lui-même :. » (titre recollé à sa phrase)


def phrases_lore():
    """Toutes les phrases du lore, même découpe et même filtre que corpus.py (v1)."""
    d = json.loads((ROOT / "sources/site/content.json").read_text(encoding="utf-8"))
    parts = []
    for p in d["parts"]:
        for c in p["chapters"]:
            h = re.sub(r"<(table|svg|figure)[\s\S]*?</\1>", " ", c["html"])
            h = re.sub(r"</(h2|h3|li|td|th|p)>", ". ", h)
            parts.append(html.unescape(re.sub(r"<[^>]+>", " ", h)))
    t = re.sub(r"\s+", " ", " ".join(parts).replace("\u00a0", " "))
    t = re.sub(r"([.!?…])\s*\.", r"\1", t)
    out = []
    for s in re.findall(r"[^.!?…]+[.!?…]+", t):
        s = s.strip(" .")
        s = s + "." if s and s[-1] not in "!?…" else s
        if 25 <= len(s) <= 180 and not re.search(r"\d|\bfan\b|[()\[\]|]|chapitre|[A-Z]{3,}", s):
            out.append(s)
    return list(dict.fromkeys(out))


def texte_lore_complet():
    """Tout le texte du lore, tableaux compris, en lettres seules : le fichier du jeu contient des pages du site
    aspirées par erreur (phrases du lore, lignes de tableaux, anciennes versions), à ne pas compter comme répliques."""
    d = json.loads((ROOT / "sources/site/content.json").read_text(encoding="utf-8"))
    t = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", c["html"])) for p in d["parts"] for c in p["chapters"])
    t += " " + (HERE / "corpus.txt").read_text(encoding="utf-8")
    return norm(t)


def norm(s):
    """Lettres seules, en minuscules : sert à reconnaître une même phrase malgré la ponctuation ou les chiffres."""
    return re.sub(r"[\W\d_]+", "", (s or "").lower())


def sans_accents(s):
    return "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch))


def mots_de(t):
    return re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", t)


def bardeaux(t):
    """Suites de trois mots (pour repérer les presque-doublons)."""
    w = [x.lower() for x in re.findall(r"[^\W\d_]+", t)]
    return {" ".join(w[i:i + 3]) for i in range(len(w) - 2)}


# ---------------------------------------------------------------- 2. bancs d'écoute (jamais appris)
def textes_des_bancs():
    """Textes des bancs d'écoute : banc-ecoute (400 phrases), prono/nr5 et nr6 (tout, exemples « ex » compris), et
    dans les passes suivantes (nr7…) tout fichier de phrases écoutées (« entendu ») ou d'A/B (« orig » + « dit »)."""
    T = []
    cles = ("orig", "ref", "refn", "dit", "texte", "text", "ex")

    def parcours(x, out):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in cles and isinstance(v, str):
                    out.append(v)
                else:
                    parcours(v, out)
        elif isinstance(x, list):
            for v in x:
                parcours(v, out)

    def lit(f):
        try:
            return json.loads(f.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None

    fichiers = [ROOT / "tts-server/cache/banc-ecoute/corpus.json"]
    for d in ("nr5", "nr6"):
        fichiers += sorted((PRONO / d).glob("*.json"))
    for f in fichiers:
        x = lit(f)
        if x is not None:
            parcours(x, T)
    autres = []
    for d in sorted(PRONO.glob("nr*")):
        m = re.fullmatch(r"nr(\d+)", d.name)
        if not m or int(m.group(1)) < 7:
            continue
        for f in sorted(d.rglob("*.json")):
            if f.stat().st_size > 5_000_000:
                continue
            x = lit(f)
            items = x if isinstance(x, list) else []
            if any(isinstance(i, dict) and "orig" in i and ("entendu" in i or "dit" in i) for i in items[:50]):
                parcours(items, T)
                autres.append(str(f.relative_to(PRONO)))
    return [t for t in T if len(t) >= 3], autres


class Banc:
    """Fuite vers les bancs : même phrase, phrase contenue dans un texte du banc (titres recollés sans ponctuation
    dans les bancs du lore), texte du banc contenu dans la phrase, ou presque la même (difflib ≥ 0,85)."""

    def __init__(self, textes):
        self.exact, pieces, entiers = set(), [], []
        for t in textes:
            n = norm(t)
            if not n:
                continue
            entiers.append(n)
            self.exact.add(n)
            for s in re.findall(r"[^.!?…:]+[.!?…:]*", t.replace("*", " ")):
                k = norm(s)
                if len(k) >= 8:
                    self.exact.add(k)
                if len(k) >= 20:
                    pieces.append((k, s))
        self.blob = "|".join(entiers)
        self.g20 = {n[i:i + 20] for n in entiers for i in range(len(n) - 19)}
        self.p20 = collections.defaultdict(set)
        for k in [p for p, _ in pieces] + [n for n in entiers if len(n) >= 20]:
            self.p20[k[:20]].add(k)
        self.pieces = [(k, bardeaux(s)) for k, s in dict(pieces).items()]
        self.ib = collections.defaultdict(list)
        for j, (_, b) in enumerate(self.pieces):
            for x in b:
                self.ib[x].append(j)

    def fuite(self, *textes):
        for t in textes:
            k = norm(t)
            if not k:
                continue
            if k in self.exact:
                return "même phrase"
            if len(k) >= 20 and k[:20] in self.g20 and k in self.blob:
                return "contenue dans le banc"
            for i in range(len(k) - 19):
                L = self.p20.get(k[i:i + 20])
                if L and any(k.startswith(p, i) for p in L):
                    return "contient une phrase du banc"
        b = bardeaux(textes[0])
        if len(b) >= 3:
            cnt = collections.Counter(j for x in b for j in self.ib.get(x, ()))
            k = norm(textes[0])
            for j, n in cnt.most_common(40):
                if n >= max(2, 0.3 * len(b)) and difflib.SequenceMatcher(None, k, self.pieces[j][0]).ratio() >= 0.85:
                    return "presque la même"
        return None


# ---------------------------------------------------------------- 3. filtres des répliques
# Le fichier du jeu contient aussi des restes de code et de pages du site aspirés par erreur, des liens, des listes de
# chiffres romains du lore, et du « gobelin » chiffré (chaque lettre décalée d'un cran : « Npb uspq pddvqf » = « Moa
# trop occupé ») ou écrit à l'envers. La voix maître les lirait n'importe comment : on les écarte.
CODE = re.compile(r"[{}<>=$\\|`]|=>|&&|\|\||\w\.\w+\(|\(\)|\S;|https?:|www\.|\.(?:com|fr|net|org)\b|\b[a-z]+[A-Z][a-zA-Z]*\(|Jojotora\w|\w+Jojotora")
ROMAINS_LISTE = re.compile(r"\b[IVXL]{1,6} , [IVXL]{1,6}\b")
EN = re.compile("[ɹɒɪθðɐʌæʊɜ]|aɪ|eɪ|əʊ|aʊ|ɔɪ|iː|uː|ɑː|ɔː")   # son anglais (même règle que prono/ph.py)
# défauts de parole écrits par le jeu : chuintement (« chuis »), zézaiement (« zens »), « ye » pour « je », r -> l
# (« tlop »), nez bouché (« blus », « beilleur », « drouve »), « gueu » ; une seule retouche par mot
DEFAUTS = [("ch", "s"), ("ch", "ss"), ("ch", "c"), ("sh", "s"), ("z", "s"), ("s", "z"), ("y", "j"), ("j", "z"),
           ("l", "r"), ("b", "m"), ("b", "p"), ("d", "n"), ("d", "t"), ("g", "j"), ("v", "j"), ("gu", "j"), ("ze", "se")]


class Trigrammes:
    """Ressemblance au français, lettre par lettre (trigrammes appris sur tout le texte du jeu et du lore)."""

    def __init__(self, textes):
        self.c3, self.c2 = collections.Counter(), collections.Counter()
        for t in textes:
            for w in self.mots(t):
                for i in range(len(w) - 2):
                    self.c3[w[i:i + 3]] += 1
                    self.c2[w[i:i + 2]] += 1

    @staticmethod
    def mots(t):
        return ["^" + w.lower() + "$" for w in re.findall(r"[^\W\d_]+", t)]

    def score(self, t):
        s = n = 0
        for w in self.mots(t):
            for i in range(len(w) - 2):
                s += math.log((self.c3[w[i:i + 3]] + 0.1) / (self.c2[w[i:i + 2]] + 3))
                n += 1
        return s / n if n else 0.0


def charabia(s, tri, an):
    """Part des mots qui ne ressemblent à rien de français (langue des gobelins en « -zbz », bruits « Rrrmmbl »,
    Cthulhu…) ; les noms, interjections, mots du tic et mots étirés ne comptent pas."""
    ws = [x for w in mots_de(s) for x in re.split(r"['’]", w) if x]    # « j'ai » -> « j », « ai »
    if not ws:
        return 1.0
    # parler sans première lettre (« 'e 'ais 'e 'ouper en 'eux ») : illisible pour la voix maître
    if len(re.findall(r"(?<![^\W\d_])'[^\W\d_]", s)) >= 2:
        return 1.0
    # au moins deux mots et pas un seul mot courant du français : liste de noms inventés, langue des monstres
    # (« Bleugleubleu Pik Pikiik », « Grouk grouik gronque », Cthulhu), sauf une suite d'interjections (« Hé hé hé »)
    if len(ws) >= 2 and not any(an.vocab.get(w.lower(), 0) >= 8 for w in ws) \
            and not all(w.lower() in INTERJ for w in ws):
        return 1.0
    n = 0
    for j, w in enumerate(ws):
        lw = w.lower()
        # une majuscule en tête de phrase ne dit pas que c'est un nom (« Rrrmmbl… »)
        nom = j > 0 and w[0].isupper() and not w.isupper()
        if lw in INTERJ or nom or an.tic_mot(lw) or an.etire_mot(lw):
            continue
        if lw.endswith("bz") or (len(lw) >= 3 and not re.search(r"[aeiouyàâäéèêëîïôöùûüœ]", lw)) \
                or (an.vocab.get(lw, 0) < 3 and tri.score(lw) < -3.3):
            n += 1
    return n / len(ws)


def decale(t, k):
    """César : décale chaque lettre ASCII de k crans."""
    def f(m):
        c = m.group(0)
        b = ord("a") if c.islower() else ord("A")
        return chr((ord(c) - b + k) % 26 + b)
    return re.sub(r"[A-Za-z]", f, t)


def a_l_envers(t):
    return " ".join(w[::-1] for w in t.split()[::-1])


# ---------------------------------------------------------------- 4. sons (espeak, comme la page)
from piper.phonemize_espeak import EspeakPhonemizer   # noqa: E402  (venv de tts-server)

ESPEAK = EspeakPhonemizer()
VOY = set("aeiouyøœɛɔəɑ")
PONCT = set(",.!?…;:«»—\"()-")
PONCT_MOT = "«»\"'’.,!?…;:()—-"


def phonemes(texte, cache):
    if texte not in cache:
        cache[texte] = "".join("".join(x) for x in ESPEAK.phonemize("fr", texte))
    return cache[texte]


def segments(ph):
    """Chaîne espeak -> liste de sons ; « # » = limite de mot ou pause. L'accent (ˈ) et le tiret de piper sont
    retirés ; la longueur (ː) et le tilde de nasale restent collés au son (« aː » de Râh n'est pas « a »)."""
    out = ["#"]
    for c in ph:
        if c in "ˈˌ-":
            continue
        if c == " " or c in PONCT:
            if out[-1] != "#":
                out.append("#")
        elif c in "\u0303ː" and out[-1] != "#":
            out[-1] += c
        else:
            out.append(c)
    if out[-1] != "#":
        out.append("#")
    return out


# ---------------------------------------------------------------- 5. durée estimée
# Étalonnée sur l'audio v1 (donnees/groupe : 12 voix × ~590 phrases gardées) : durée de parole (silences de début et de
# fin retirés) = a × sons + b × pauses + c, moyenne des 12 voix. Estelle parle le plus vite (36,6 min pour le corpus v1,
# le « 37 min » du plan), Javert et fr-29 le plus lentement (~53 min) ; la voix moyenne : 48 min.
# Valeurs de secours (mesurées le 23/12/2026) si l'audio v1 n'est plus là.
ETALON_DEFAUT = {"a": 0.08258, "b": 0.3994, "c": -0.4024, "v1_min_moyenne": 48.2, "brut_sur_rogne": 1.22,
                 "v1_min_par_voix": {
                     "charles": 40.6, "estelle": 36.6, "fr-10": 45.6, "fr-11": 51.5, "fr-20": 46.9, "fr-21": 45.7,
                     "fr-23": 48.5, "fr-26": 50.5, "fr-29": 54.0, "fr-32": 53.3, "fr-35": 53.1, "javert": 51.7}}


def comptes_sons(ph):
    sons = sum(1 for c in ph if c not in " ˈˌ-\u0303ː" and c not in PONCT)
    pauses = sum(1 for c in ph if c in ",.!?…;:—")
    return sons, pauses


def etalonner(cache):
    meta = DONNEES / "groupe/metadata.csv"
    if not meta.exists():
        return ETALON_DEFAUT
    import numpy as np
    rows, par_voix, brut = [], collections.Counter(), 0.0
    for l in meta.read_text(encoding="utf-8").splitlines():
        p, v, t = l.split("|")
        try:
            w = wave.open(str(DONNEES / p))
        except (FileNotFoundError, wave.Error):
            continue
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
        w.close()
        brut += len(x) / sr
        win = int(sr * 0.01)
        e = np.sqrt((x[: len(x) // win * win].reshape(-1, win) ** 2).mean(1))
        idx = np.where(e > e.max() * 0.03)[0]
        d = (idx[-1] - idx[0] + 1) * win / sr if len(idx) else 0.0
        par_voix[v] += d
        rows.append((*comptes_sons(phonemes(t, cache)), d))
    A = np.array([[r[0], r[1], 1.0] for r in rows])
    y = np.array([r[2] for r in rows])
    (a, b, c), *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = A @ np.array([a, b, c])
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    nv = len(par_voix)
    return {"a": round(float(a), 5), "b": round(float(b), 4), "c": round(float(c), 4), "r2": round(float(r2), 3),
            "phrases_mesurees": len(rows), "v1_min_moyenne": round(sum(par_voix.values()) / nv / 60, 1),
            "brut_sur_rogne": round(brut / sum(par_voix.values()), 3),
            "v1_min_par_voix": {k: round(x / 60, 1) for k, x in sorted(par_voix.items())}}


# ---------------------------------------------------------------- 6. ce qu'on veut couvrir
# Sons faibles entendus par Whisper (prono/nouvelles_regles_5.md et _6.md) : consonne + l ou r (« boucrier »,
# « Ecafip », « panopie »), b ou p après nasale (« ondre »), schwa (« je n'm'y »), z.
GROUPES = ["kl", "bl", "pl", "ɡl", "fl", "kʁ", "bʁ", "pʁ", "tʁ", "dʁ", "ɡʁ", "fʁ"]
NASALES_BP = [n + c for n in ("ɑ̃", "ɔ̃", "ɛ̃", "œ̃") for c in "bp"]
# La cible doit être écrite dans le mot : « appeler » (aple), « Gobelin » (ɡoblɛ̃), « tomberas » (tɔ̃bʁa) n'ont un « pl »,
# un « bl », un « bʁ » que parce qu'espeak avale un e muet ; la voix maître peut le dire, la cible n'est pas sûre.
ORTHO = {"kl": r"(?:c|k|q|ck)h?l", "bl": "bl", "pl": "pl", "ɡl": "gl", "fl": "(?:f|ph)l", "kʁ": r"(?:c|k|q|ck)h?r",
         "bʁ": "br", "pʁ": "pr", "tʁ": "th?r", "dʁ": "dr", "ɡʁ": "gr", "fʁ": "(?:f|ph)r"}
for _n in NASALES_BP:
    ORTHO[_n] = "[nm]" + _n[-1]
PETITS_MOTS = ["les", "aux", "ses", "est", "ces", "cet", "toi", "leur"]
# Interjections, après forSpeech (« Pfff » -> « Pfeuh », « Grrr » -> « Grreuh ») et prononcer (« Rah » -> « Râh »,
# « Wa » -> « Ouâ », « hips » -> « hic »).
INTERJ = {"râh", "rah", "raah", "ouâ", "hic", "heum", "hum", "hmm", "pfeuh", "grreuh", "brreuh", "tsseuh", "zzeuh",
          "ah", "oh", "eh", "hé", "hein", "bah", "ouh", "aïe", "ouf", "ha", "hi", "ho", "hu", "beuh", "bof", "pouah",
          "zut", "chut", "hop", "oups", "ohé", "euh", "ouais", "mouais", "hourra", "holà", "bwah", "gniark", "miam",
          "ahem", "ahah", "oho", "aha", "hihi", "haha", "rooh", "roh", "pff", "tss", "psst", "hé hé", "ohoh", "bouh",
          "hm", "hmpf", "heu", "heuh", "ben", "boum", "crac", "paf", "vlan", "splotch", "ouille", "ouïe", "nan",
          "grr", "grrr", "brr", "pfff", "sniff", "snif", "mph", "grmph", "humpf", "hmph", "pfuit", "ouah", "wouah"}
INTERJ_FAIBLES = {"râh", "hic", "ouâ", "heum", "pfeuh"}
NON_NOMS = {"Jojotora", "Dieu", "Dame", "Maître", "Monsieur", "Madame", "Mademoiselle", "Sire", "Roi", "Reine",
            "Seigneur", "Capitaine", "Général", "Professeur", "Docteur", "Frère", "Sœur", "Père", "Mère", "Grand"}

# Poids : premier exemple d'une unité = poids ; le n-ième vaut poids × K / (K + n) (rendement décroissant ; K grand =
# on en veut beaucoup). Les sons faibles comptent par mot qui les porte (« grpm » : un mot de plus apprend plus qu'un
# 9e « clic » dans la même phrase) et au plus 2 fois par phrase (« grp »).
POIDS = {
    "di": (1.0, 2),        # paire de sons quelconque
    "tri": (0.35, 1),      # suite de trois sons
    "grp": (3.0, 60),      # consonne + l / r, dans un vrai mot (2 par phrase au plus)
    "grpm": (3.0, 1),      # … et chaque mot qui le porte (un mot nouveau vaut plus qu'un 5e « Nimbos »)
    "nas": (4.5, 40),      # nasale + b/p
    "nasm": (4.5, 1),
    "fin": (3.0, 40),      # groupe en fin de mot (« sable », « règle », « cercle », « ombre »)
    "schwa": (0.4, 400),
    "z": (0.5, 300),
    "petit": (1.5, 60),    # chacun des petits mots
    "tic": (2.5, 1),       # chaque mot du tic (r -> w) distinct
    "tic*": (1.0, 60),     # le tic en général (plafonné à TIC_MAX_S)
    "interj": (3.0, 6),    # chaque interjection distincte
    "interjf": (3.0, 30),  # les interjections faibles (Râh, hic, Ouâ, Heum, Pfeuh) : on en veut beaucoup
    "interj*": (2.5, 200),
    "q": (2.0, 200),
    "excl": (2.0, 200),
    "court": (2.0, 200),
    "nom": (1.3, 1),       # chaque nom distinct, × log(1 + phrases du jeu qui le portent)
    "nom_dico": (2.0, 1),  # nom dont la lecture a été décidée (dans le dictionnaire du site), idem
    "mot": (0.25, 1),      # chaque mot distinct (vocabulaire)
}


class Analyse:
    def __init__(self, vocab, vocab_min, mots_dico):
        self.vocab, self.vocab_min, self.mots_dico = vocab, vocab_min, mots_dico
        self._def = {}

    def tic_mot(self, lw):
        """Mot du tic r -> w : « pwince » -> « prince » existe (écrit en minuscules au moins 3 fois) ; « kiwi »,
        « wagon » n'ont pas d'équivalent en r."""
        r = lw.replace("w", "r")
        return "w" in lw and r != lw and self.vocab_min.get(r, 0) >= 3

    def tic(self, s):
        return [w.lower() for w in mots_de(s) if self.tic_mot(w.lower())]

    def detic(self, t):
        """Mots du tic remis en français (« Nous ne sewons pas twop » -> « Nous ne serons pas trop ») : Whisper
        écrit le mot normal. Dans une phrase à tic, un mot en w inconnu est aussi remis en r si sa forme en r existe
        ou ressemble plus au français (« pwinces », « démembwé », « atouws »)."""
        ligne_tic = bool(self.tic(t))

        def f(m):
            w = m.group(0)
            lw = w.lower()
            if len(w) < 3 or "w" not in lw:
                return w
            r = lw.replace("w", "r")
            if self.tic_mot(lw) or (ligne_tic and self.vocab.get(lw, 0) < 2 and (
                    self.vocab.get(r, 0) >= 1 or self.tri.score(r) > self.tri.score(lw) + 0.3)):
                return w.replace("w", "r").replace("W", "R")
            return w
        return re.sub(r"[^\W\d_]+", f, t)

    def ref(self, t):
        """Texte de référence pour Whisper : tic remis en français, voyelles doublées pour l'effet ramenées au mot
        (« atroocement » -> « atrocement »)."""
        def f(m):
            w = m.group(0)
            if re.search(r"([aeiouyéèêàâîôû])\1", w.lower()) and self.etire_mot(w.lower()):
                return re.sub(r"([aeiouyéèêàâîôûAEIOUYÉÈÊÀÂÎÔÛ])\1+", r"\1", w)
            return w
        return re.sub(r"[^\W\d_]+", f, self.detic(t))

    def etire_mot(self, lw):
        if re.search(r"([^\W\d_])\1\1", lw):
            return True
        # voyelles doublées (« Jee suuiis ») : le mot dédoublé est au moins 10 fois plus courant (« créé » reste)
        if re.search(r"([aeiouyéèêàâîôû])\1", lw):
            base = re.sub(r"([aeiouyéèêàâîôû])\1+", r"\1", lw)
            return self.vocab_min.get(base, 0) >= 3 and self.vocab_min.get(lw, 0) * 10 < self.vocab_min[base]
        return False

    def etire(self, s):
        return any(self.etire_mot(w.lower()) for w in mots_de(s))

    @staticmethod
    def cris(s):
        caps = [w for w in mots_de(s) if len(w) >= 2 and w.isupper() and not re.fullmatch(r"[IVXLC]+", w)]
        return len(caps) >= 2 or any(len(w) >= 4 for w in caps)

    def noms(self, s):
        """Noms propres : majuscule hors début de phrase, jamais (ou presque) écrit en minuscule ailleurs."""
        out = []
        for m in re.finditer(r"[^\W\d_]+(?:-[^\W\d_]+)*", s):
            w = m.group(0)
            if not w[0].isupper() or w.isupper() or w in NON_NOMS:
                continue
            avant = s[: m.start()].rstrip()
            if not avant or avant[-1] in ".!?…«\"—:*":
                if w not in self.mots_dico:      # en tête de phrase, seul le dictionnaire dit si c'est un nom
                    continue
            if self.vocab_min.get(w.lower(), 0) >= 2 and w not in self.mots_dico:
                continue
            out.append(w)
        return out

    def reel(self, base, cle):
        """Le mot qui porte un son faible est un vrai mot (français courant, ou nom du jeu vu au moins 3 fois, ou nom
        du dictionnaire), pas « rlyugluglu », « gliglis », « Humpf »."""
        if not base or base in INTERJ:
            return False
        if self.vocab_min.get(base, 0) >= 20:
            return True
        if re.search(r"([^\W\d_]{2,})\1", base):           # glouglou, mogligli
            return False
        if self.vocab_min.get(base, 0) >= 3 or cle in self.mots_dico:
            return True
        return cle[:1].isupper() and self.vocab.get(base, 0) >= 3

    def deforme(self, lw):
        """Mot inconnu à une retouche d'un mot courant (zézaiement « zens », nez bouché « blus », r -> l « somble »,
        « pourquoich »)."""
        if lw in self._def:
            return self._def[lw]
        V = self.vocab_min
        r = False
        if len(lw) >= 4 and self.vocab.get(lw, 0) < 2 and not self.tic_mot(lw):
            for a, b in DEFAUTS:
                i = lw.find(a)
                while i >= 0 and not r:
                    v = lw[:i] + b + lw[i + len(a):]
                    r = len(v) >= 3 and V.get(v, 0) >= 20
                    i = lw.find(a, i + 1)
                if r:
                    break
        self._def[lw] = r
        return r

    def cibles(self, c, cache):
        """Sons faibles de la phrase, mot par mot (sons du mot seul) : le mot envoyé, le mot de référence (ce que
        Whisper doit écrire), le son, en fin de mot ou non, vrai mot ou non, contrôle strict ou non."""
        td, tr = c["d"].split(), c["ref"].split()
        ali = len(td) == len(tr)
        out = []
        for i, t in enumerate(td):
            w = t.strip(PONCT_MOT)
            if not re.search(r"[^\W\d_]", w):
                continue
            seq = segments(phonemes(w, cache))
            orth = sans_accents(w.lower())
            tg, fin = [], []
            for j in range(len(seq) - 2):
                a, b = seq[j], seq[j + 1]
                if a == "#" or b == "#" or a + b not in ORTHO or not re.search(ORTHO[a + b], orth):
                    continue
                tg.append(a + b)
                if a + b in GROUPES and seq[j + 2] == "#":
                    fin.append(a + b)
            if not tg:
                continue
            mref = tr[i].strip(PONCT_MOT) if ali else None
            base = re.split(r"['’]", (mref or w).lower())[-1]
            cle = re.split(r"['’]", mref or w)[-1]
            reel = self.reel(base, cle)
            out.append({"mot": w, "mot_ref": mref, "base": base, "cibles": tg, "fin": fin, "reel": reel,
                        "strict": bool(reel and mref and self.vocab_min.get(base, 0) >= 20
                                       and not self.tic_mot(w.lower()) and sans_accents(w.lower()) == sans_accents(mref.lower()))})
        return out

    def unites(self, c):
        """Unités couvertes par une phrase : (type, clé) -> nombre d'occurrences."""
        u = collections.Counter()
        seq = c["seq"]
        for i in range(len(seq) - 1):
            a, b = seq[i], seq[i + 1]
            if a == "#" and b == "#":
                continue
            u[("di", a + " " + b)] += 1
            if i < len(seq) - 2 and b != "#":
                u[("tri", a + " " + b + " " + seq[i + 2])] += 1
        gen = collections.Counter()
        for t in c["cib"]:
            if not t["reel"]:
                continue
            for p in t["cibles"]:
                typ = "grp" if p in GROUPES else "nas"
                gen[(typ, p)] += 1
                u[(typ + "m", p + "|" + t["base"])] = 1
            for p in t["fin"]:
                u[("fin", p)] = 1
        for k, n in gen.items():
            u[k] = min(2, n)
        for p in seq:
            if p == "ə":
                u[("schwa", "ə")] += 1
            elif p == "z":
                u[("z", "z")] += 1
        toks = [w.lower() for w in mots_de(c["d"])]
        for w in toks:
            if w in PETITS_MOTS:
                u[("petit", w)] += 1
            u[("mot", w)] += 1
        # une interjection compte une fois par phrase : « ha ha ha ha ha » n'apprend pas cinq fois plus que « ha ! »
        for w in set(toks) & INTERJ:
            u[("interjf" if w in INTERJ_FAIBLES else "interj", w)] = 1
            u[("interj*", "*")] += 1
        for w in c["tic"]:
            u[("tic", w)] += 1
            u[("tic*", "*")] += 1
        d = c["d"].rstrip(" »\"")
        if "?" in d:
            u[("q", "*")] += 1
        if "!" in d:
            u[("excl", "*")] += 1
        if len(c["d"]) < 25:
            u[("court", "*")] += 1
        for n in self.noms(c["s"]):
            u[("nom_dico" if n in self.mots_dico else "nom", n)] += 1
        return u


# Les unités sont numérotées et rangées en deux tableaux d'entiers par phrase : ~100 000 candidates × ~150 unités
# tiendraient mal en mémoire sous forme de dictionnaires.
CLES, POIDS_ID, K_ID = {}, [], []


def compacte(u):
    ids, ns = array("i"), array("i")
    for (t, k), n in u.items():
        i = CLES.get((t, k))
        if i is None:
            i = CLES[(t, k)] = len(POIDS_ID)
            POIDS_ID.append(POIDS[t][0])
            K_ID.append(POIDS[t][1])
        ids.append(i)
        ns.append(n)
    return ids, ns


def gain(u, compte):
    g = 0.0
    ids, ns = u
    for i, n in zip(ids, ns):
        w, K, c0 = POIDS_ID[i], K_ID[i], compte[i]
        for j in range(n):
            g += w * K / (K + c0 + j)
    return g


def cout(dur):
    # ~1 s fixe par phrase (une phrase de plus = une prise de plus à générer et vérifier) ; au-delà de 10 s, chaque
    # seconde compte double : les très longues phrases apprennent moins par seconde et ratent plus souvent au contrôle.
    return dur + 1.0 + 1.0 * max(0.0, dur - 10.0)


def facteur(c):
    # Didascalies (*soupire*) : lues seulement si le joueur choisit la voix du narrateur, et c'est de la narration,
    # que le lore apporte déjà : elles comptent moins. Une phrase du lore déjà enregistrée en v1 (même texte) ne coûte
    # pas de génération : un peu préférée.
    return (0.6 if c.get("n") else 1.0) * (1.2 if c.get("v1_audio") else 1.0)


class Contraintes:
    """Plafonds de la sélection (tic, troll, parler déformé, gabarits) et presque-doublons des phrases déjà prises."""

    def __init__(self):
        self.tic_s, self.troll, self.biz = 0.0, 0, 0
        self.gab = collections.Counter()
        self.ib = collections.defaultdict(list)

    def admet(self, c):
        if c.get("pris"):
            return False
        if c["tic"] and self.tic_s + c["dur"] > TIC_MAX_S:
            return False
        if c.get("troll") and self.troll >= TROLL_MAX:
            return False
        if c.get("bizarre") and self.biz >= BIZARRE_MAX:
            return False
        if c.get("gab") and self.gab[c["gab"]] >= GABARIT_MAX:
            return False
        b = c["bd"]
        if len(b) >= 3:
            cnt = collections.Counter(j for x in b for j in self.ib.get(x, ()))
            if cnt and cnt.most_common(1)[0][1] >= 0.6 * len(b):
                return False
        return True

    def prend(self, c, compte):
        c["pris"] = True
        if c["tic"]:
            self.tic_s += c["dur"]
        self.troll += bool(c.get("troll"))
        self.biz += bool(c.get("bizarre"))
        if c.get("gab"):
            self.gab[c["gab"]] += 1
        for x in c["bd"]:
            self.ib[x].append(id(c))
        for i, n in zip(*c["u"]):
            compte[i] += n


def choisir(cands, budget_s, compte, K):
    """Glouton paresseux : le gain d'une phrase ne fait que baisser quand d'autres sont prises (rendement
    décroissant), donc une valeur ancienne en tête de tas est une borne haute ; on ne recalcule que celle-là.
    Une phrase refusée par un plafond le reste (les plafonds ne font que se remplir)."""
    tas = [(-gain(c["u"], compte) * facteur(c) / cout(c["dur"]), i) for i, c in enumerate(cands) if K.admet(c)]
    heapq.heapify(tas)
    pris, total = [], 0.0
    while tas and total < budget_s:
        _, i = heapq.heappop(tas)
        c = cands[i]
        if not K.admet(c):
            continue
        s = gain(c["u"], compte) * facteur(c) / cout(c["dur"])
        if tas and s < -tas[0][0] - 1e-12:
            heapq.heappush(tas, (-s, i))
            continue
        if s <= 0:
            break
        pris.append(c)
        total += c["dur"]
        K.prend(c, compte)
    return pris, total


def texte_force(c):
    return " ".join((c["ref"], c["d"], c["s"])).lower()


def imposer(cands, deja, compte, K):
    """Au moins FORCE_MIN phrases par mot raté à l'écoute : parmi les candidates qui le portent, la meilleure par
    seconde à chaque tour."""
    pris, bilan = [], {}
    for nom, rx in FORCES.items():
        r = re.compile(rx)
        dispo = [c for c in cands if r.search(texte_force(c)) and not c.get("bizarre")]   # pas les virelangues
        n = sum(1 for c in deja + pris if r.search(texte_force(c)))
        avant = n
        while n < FORCE_MIN:
            ok = [c for c in dispo if K.admet(c)]
            if not ok:
                break
            c = max(ok, key=lambda c: gain(c["u"], compte) * facteur(c) / cout(c["dur"]))
            pris.append(c)
            K.prend(c, compte)
            n += 1
        bilan[nom] = {"candidates": len(dispo), "deja": avant, "imposees": n - avant}
    return pris, bilan


# ---------------------------------------------------------------- 7. bilan
def bilan(phrases, an, df_noms=None):
    b = collections.Counter()
    noms, noms_dico = set(), set()
    porteurs = collections.defaultdict(set)
    for c in phrases:
        uc = an.unites(c)
        for (t, k), n in uc.items():
            if t in ("grp", "nas", "petit", "interj", "interjf"):
                b[f"{t}:{k}"] += n
                b[f"{t}:{k}:phrases"] += 1
            elif t in ("schwa", "z", "tic*", "interj*"):
                b[t] += n
            elif t in ("q", "excl", "court"):
                b[t] += 1
            elif t == "nom":
                noms.add(k)
            elif t == "nom_dico":
                noms_dico.add(k)
        # occurrences de vrais mots (toutes, pas plafonnées) et mots porteurs distincts
        for t in c["cib"]:
            if t["reel"]:
                for p in t["cibles"]:
                    b[f"occ:{p}"] += 1
                    porteurs[p].add(t["base"])
        b["cris"] += an.cris(c["d"])
        b["etire"] += an.etire(c["d"])
    tic = {w for c in phrases for w in c["tic"]}
    interj = {w for c in phrases for w in set(x.lower() for x in mots_de(c["d"])) & INTERJ}
    n = len(phrases) or 1
    res = {
        "phrases": len(phrases),
        "minutes_estimees": round(sum(c["dur"] for c in phrases) / 60, 1),
        "groupes_consonne_l_r": {g: b[f"occ:{g}"] for g in GROUPES},
        "groupes_phrases": {g: b[f"grp:{g}:phrases"] for g in GROUPES},
        "groupes_mots_porteurs": {g: len(porteurs[g]) for g in GROUPES},
        "nasale_b_p": {g: b[f"occ:{g}"] for g in NASALES_BP},
        "nasale_mots_porteurs": {g: len(porteurs[g]) for g in NASALES_BP},
        "schwa": b["schwa"], "z": b["z"],
        "petits_mots": {w: b[f"petit:{w}"] for w in PETITS_MOTS},
        "tic_occurrences": b["tic*"], "tic_mots_distincts": len(tic),
        "tic_phrases": sum(1 for c in phrases if c["tic"]),
        "tic_minutes": round(sum(c["dur"] for c in phrases if c["tic"]) / 60, 1),
        "interjections": b["interj*"], "interjections_distinctes": sorted(interj),
        "interjections_faibles_phrases": {w: b[f"interjf:{w}:phrases"] for w in sorted(INTERJ_FAIBLES)},
        "phrases_etirees_apres_la_page": b["etire"], "phrases_cris_apres_la_page": b["cris"],
        "questions": b["q"], "exclamations": b["excl"], "courtes_moins_25": b["court"],
        "part_questions": round(b["q"] / n, 3), "part_exclamations": round(b["excl"] / n, 3),
        "part_courtes": round(b["court"] / n, 3),
        "noms_distincts": len(noms) + len(noms_dico), "noms_lecture_decidee": len(noms_dico),
    }
    if df_noms:
        tot = sum(df_noms.values()) or 1
        res["noms_part_des_occurrences_du_jeu"] = round(sum(df_noms.get(k, 0) for k in noms | noms_dico) / tot, 3)
    return res


def cibles_sortie(c):
    return [{"mot": t["mot"], "mot_ref": t["mot_ref"], "cibles": t["cibles"], "strict": t["strict"]}
            for t in c["cib"] if t["reel"]]


# ---------------------------------------------------------------- main
def main():
    jeu_brut = json.loads((ROOT / "tts-server/cache/reprise/corpus_tout.json").read_text(encoding="utf-8"))
    jeu_brut = list(dict.fromkeys(x.strip() for x in jeu_brut if isinstance(x, str) and x.strip()))
    v1_lore = [l.strip() for l in (HERE / "corpus.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    v1_rep = [l.strip() for l in (HERE / "repliques.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    ecrit_brut = [l.strip() for l in (HERE / "repliques_v2.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    lore_tout = phrases_lore()
    lore_neuf = [s for s in lore_tout if s not in set(v1_lore)]

    print("Préparation du texte (découpe de la page, forSpeech + prononcer, node)…", flush=True)
    R = preparer(jeu_brut, ecrit_brut, [propre_lore(s) for s in v1_lore + lore_neuf])
    mots_dico = set(R["mots"])
    print(f"  didascalies en ligne retirées comme la page : {R['inline']}")

    cache = json.loads(CACHE_PH.read_text(encoding="utf-8")) if CACHE_PH.exists() else {}
    print("Étalonnage de la durée sur l'audio v1…", flush=True)
    et = etalonner(cache)
    print(f"  durée ≈ {et['a']} s/son + {et['b']} s/pause + {et['c']} s ; v1 = {et['v1_min_moyenne']} min "
          f"(voix moyenne, gardées){', R² ' + str(et['r2']) if 'r2' in et else ''} ; brut/rogné {et['brut_sur_rogne']}")

    def duree(ph):
        n, p = comptes_sons(ph)
        return max(0.6, et["a"] * n + et["b"] * p + et["c"])

    # vocabulaire du français du jeu et du lore (pour reconnaître noms, tic, mots étirés)
    tous = collections.Counter()
    for t in jeu_brut + lore_tout:
        for w in mots_de(t.lower()):
            tous[w] += 1
            if "'" in w or "’" in w:
                tous.update(x for x in re.split(r"['’]", w) if x)
    minus = collections.Counter()      # « en minuscule ailleurs » : seulement les occurrences écrites en minuscules
    for t in jeu_brut + lore_tout:
        for w in mots_de(t):
            if w.islower():
                minus[w] += 1
                if "'" in w or "’" in w:
                    minus.update(x for x in re.split(r"['’]", w) if x)
    an = Analyse(tous, minus, mots_dico)
    tri = an.tri = Trigrammes(jeu_brut + lore_tout)

    bancs, bancs_nr7 = textes_des_bancs()
    banc = Banc(bancs)
    print(f"Bancs d'écoute : {len(bancs)} textes ({len(bancs_nr7)} fichiers des passes ≥ 7 : {', '.join(bancs_nr7) or '—'})",
          flush=True)

    meta = DONNEES / "groupe/metadata.csv"
    audio_v1 = collections.defaultdict(set)
    if meta.exists():
        for l in meta.read_text(encoding="utf-8").splitlines():
            p, v, t = l.split("|")
            audio_v1[t].add(v)

    raisons = collections.Counter()
    vus = set()

    def prepare(c, src):
        c["ph"] = phonemes(c["d"], cache)
        c["seq"] = segments(c["ph"])
        c["dur"] = duree(c["ph"])
        c["src"] = src
        c.setdefault("ref", c["f"])
        c["tic"] = an.tic(c["f"]) if src != "lore" else []
        c["cib"] = an.cibles(c, cache)
        c["bd"] = bardeaux(c["d"])
        c["u"] = compacte(an.unites(c))
        return c

    # le lore d'abord : ses phrases sont réservées au lore (une copie aspirée dans le fichier du jeu sera écartée)
    lore_v1, lore_n, ecart_lore = [], [], collections.Counter()
    nv1 = len(v1_lore)
    for i, c in enumerate(R["lore"]):
        r = banc.fuite(c["s"], c["d"])
        if r:
            ecart_lore[r] += 1
            continue
        if norm(c["d"]) in vus:
            continue
        vus.add(norm(c["d"]))
        c["v1"] = i < nv1
        c["v1_audio"] = len(audio_v1.get(c["d"], ()))
        (lore_v1 if i < nv1 else lore_n).append(prepare(c, "lore"))
    print(f"Lore : {len(lore_v1)} phrases v1 + {len(lore_n)} nouvelles (écartées, bancs d'écoute : {dict(ecart_lore)})")
    lore_norm = {norm(c["s"]) for c in R["lore"]} | {norm(c["d"]) for c in R["lore"]}
    blob = texte_lore_complet()

    def mots_inconnus(s):
        """Mots (hors noms, interjections, tic) jamais vus en minuscules : part de la phrase."""
        ws = mots_de(s)
        n = k = 0
        for w in ws:
            lw = re.split(r"['’]", w.lower())[-1]
            if not lw or lw in INTERJ or an.tic_mot(lw) or not w[0].islower():
                continue
            n += 1
            k += an.vocab.get(lw, 0) < 2 and tri.score(lw) < -2.8
        return k, n

    def begaie(s):
        """« p-pas », « beu-bien », « mi-mission » ; pas « moi-même », « non-naturelle », « tue-tête »."""
        for m in re.finditer(r"(?<![^\W\d_])(([^\W\d_])[^\W\d_]{0,2})-(\2[^\W\d_]*)", s, re.I):
            pre, suite = m.group(1).lower(), m.group(3).lower()
            if len(pre) == 1 or suite.startswith(pre) or an.vocab.get(pre, 0) < 20:
                return True
        return False

    def virelangue(s):
        """« Clic clac cloc qui claquetis cloque… » : les mots (4 lettres et plus) commencent presque tous pareil."""
        ws = [w.lower() for w in re.findall(r"[^\W\d_]{4,}", s)]
        if len(ws) < 4:
            return False
        n = collections.Counter(w[:2] for w in ws).most_common(1)[0][1]
        return n >= 4 and n >= 0.6 * len(ws)

    def bizarre(c):
        s = c["s"]
        if begaie(s):
            return "bégaiement"
        if virelangue(s):
            return "virelangue"
        dfm = [w for w in mots_de(s.lower()) if an.deforme(re.split(r"['’]", w)[-1])]
        if len(dfm) >= 2:
            return "parler déformé"
        k, n = mots_inconnus(s)
        if n >= 2 and k / n >= 0.34:
            return "mots inconnus"
        noms = an.noms(s)
        if len(noms) >= 4 and "," not in s and len(noms) >= 0.4 * len(mots_de(s)):
            return "liste de noms"
        return None

    def gabarit(s):
        g = re.sub(r"(?<=\s)[A-ZÀ-ÖØ-ÞŒ][^\W\d_]*(?:-[^\W\d_]+)*", "X", s)
        return g.lower().strip() if "X" in g else None

    def garde(c, ecrit=False):
        s, f, d = c["s"], c["f"], c["d"]
        lettres_d = sum(ch.isalpha() for ch in d)
        if not 3 <= len(d) <= MAX_CAR or lettres_d < MIN_LETTRES:
            return "trop court (< 8 lettres)" if lettres_d < MIN_LETTRES else "longueur"
        if re.match(r"[^\w]*[a-zà-öø-ÿœ]", d) and len(d) < 20:
            return "fragment (minuscule, < 20 car.)"
        lettres = sum(ch.isalpha() for ch in s)
        if lettres / max(1, len(s.replace(" ", ""))) < 0.6:
            return "peu de lettres"
        if CODE.search(s) or ROMAINS_LISTE.search(s) or re.search(r"\sch\.$", d):
            return "code / lien / liste / sommaire"
        k = norm(d)
        if not ecrit:
            ns, nl = norm(s), norm(jeu_brut[c["l"]])
            if ns in lore_norm or k in lore_norm or nl in lore_norm or (len(ns) >= 15 and ns in blob):
                return "texte du site"
            if nl in banc.exact:
                return "banc d'écoute"
        if banc.fuite(s, f, d):
            return "banc d'écoute"
        if k in vus:
            return "doublon"
        if re.search(r"([^\W\d_])\1{2,}", unicodedata.normalize("NFC", d), re.I):
            return "lettres répétées (« Sssi », « Mmmaître »)"
        if re.search(r"(?i)\b(?:un|le|du|ce|gros|petit|seul|vrai) hic\b", s):
            return "« un hic » (le dictionnaire y met une pause)"
        if not ecrit:
            if sum(ch.isalpha() for ch in s) >= 8:
                sc = tri.score(s)
                if tri.score(decale(s, -1)) - sc > 0.7 or tri.score(a_l_envers(s)) - sc > 0.7:
                    return "chiffré / à l'envers"
            for w in mots_de(s):
                lw = w.lower()
                if w.islower() and len(lw) >= 5 and an.vocab.get(lw, 0) < 2 and lw.isascii() and any(
                        len(v) >= 5 and an.vocab_min.get(v, 0) >= 5 for v in (decale(lw, -1), decale(lw, 1), lw[::-1])):
                    return "chiffré / à l'envers"
            if charabia(s, tri, an) >= 0.4:
                return "charabia"
        ph = phonemes(d, cache)
        if EN.search(ph):
            return "son anglais"
        mots_ph = [w for w in re.split(r"[ ,.!?…;:«»—\"]+", ph) if w]
        if any(w.count("ˌ") >= 2 for w in mots_ph):
            return "épelé par espeak (« Hhh », « Mph », chiffré)"
        if any(len(w) > 1 and not (VOY & set(w)) for w in re.split(r"[ ,.!?…;:«»—\"-]+", ph.replace("ˈ", "")) if w):
            return "mot sans voyelle"
        vus.add(k)
        c["ref"] = an.ref(f)
        c["troll"] = bool(re.search(r"(?<![^\W\d_])[MmTt]oâ", d))
        c["bizarre"] = None if ecrit else bizarre(c)
        c["gab"] = None if ecrit else gabarit(s)
        return None

    ecrit = []
    for c in R["ecrit"]:
        r = garde(c, ecrit=True)
        if r:
            raisons["écrites : " + r] += 1
        else:
            ecrit.append(prepare(c, "ecrit"))
    jeu = []
    exemples = collections.defaultdict(list)          # pour relire les filtres (donnees/, hors dépôt)
    for c in R["jeu"]:
        r = garde(c)
        if r:
            raisons[r] += 1
            exemples[r].append(c["s"])
        else:
            jeu.append(prepare(c, "jeu"))
            if c["bizarre"]:
                exemples["plafonnée : " + c["bizarre"]].append(c["s"])
    import random
    rnd = random.Random(1)
    (DONNEES / "corpus_v2_ecartees.json").write_text(json.dumps(
        {k: rnd.sample(v, min(40, len(v))) for k, v in sorted(exemples.items())}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"Répliques candidates : {len(jeu)} phrases + {len(ecrit)} écrites (écartées : {dict(raisons)})", flush=True)
    print(f"  dont à plafonner : {dict(collections.Counter(c['bizarre'] for c in jeu if c['bizarre']))}, "
          f"tic {sum(1 for c in jeu if c['tic'])}, troll {sum(1 for c in jeu if c['troll'])}")

    # Une suite de sons présente dans moins de 5 phrases candidates est une bizarrerie (nom unique, onomatopée) :
    # elle ne vaut rien. Sinon le choix courrait après le charabia, plein de suites rares.
    df = collections.Counter(i for c in lore_v1 + lore_n + jeu for i in set(c["u"][0]))
    rares = 0
    for (t, k), i in CLES.items():
        if t in ("di", "tri") and df[i] < 5:
            POIDS_ID[i] = 0.0
            rares += 1
    print(f"Suites de sons trop rares (sans valeur) : {rares}")
    # Noms : un nom que le jeu dit souvent (Rattrosque, Mustam…) vaut plus qu'un nom vu une fois.
    df_jeu = collections.Counter(i for c in jeu for i in set(c["u"][0]))
    df_noms = {}
    for (t, k), i in CLES.items():
        if t in ("nom", "nom_dico"):
            POIDS_ID[i] = POIDS[t][0] * math.log(1 + max(1, df_jeu[i]))
            df_noms[k] = df_jeu[i]

    DONNEES.mkdir(exist_ok=True)
    CACHE_PH.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")

    # --- sélection : 90 min (lore 30 %, puis répliques écrites, mots imposés, choix glouton), puis la réserve
    compte = collections.Counter()      # numéro d'unité -> exemples déjà pris
    K = Contraintes()
    lore_cands = lore_v1 + lore_n

    def part_lore(budget):
        p, t = choisir(lore_v1, budget, compte, K)
        if t < budget:
            p2, t2 = choisir(lore_n, budget - t, compte, K)
            p, t = p + p2, t + t2
        return p, t

    budget = CIBLE_MIN * 60
    pris_lore, t_lore = part_lore(budget * PART_LORE)
    pris_ecrit = []
    for c in ecrit:
        if K.admet(c):
            pris_ecrit.append(c)
            K.prend(c, compte)
    pris_force, bilan_force = imposer(jeu, pris_lore + pris_ecrit, compte, K)
    t_avant = t_lore + sum(c["dur"] for c in pris_ecrit + pris_force)
    pris_glouton, _ = choisir(jeu, budget - t_avant, compte, K)
    pris_jeu = pris_ecrit + pris_force + pris_glouton
    rb = RESERVE_MIN * 60
    res_lore, _ = part_lore(rb * PART_LORE)
    res_jeu, _ = choisir(jeu, rb * (1 - PART_LORE), compte, K)
    principal = pris_lore + pris_jeu
    reserve = res_lore + res_jeu
    v2 = principal + reserve
    for c in principal:
        c["partie"] = "principal"
    for c in reserve:
        c["partie"] = "reserve"
    # forces : compte final sur tout v2 (lore et glouton compris)
    for nom, rx in FORCES.items():
        r = re.compile(rx)
        bilan_force[nom]["dans_les_90_min"] = sum(1 for c in principal if r.search(texte_force(c)))
        bilan_force[nom]["avec_reserve"] = sum(1 for c in v2 if r.search(texte_force(c)))

    (HERE / "corpus_v2.txt").write_text("\n".join(c["d"] for c in v2) + "\n", encoding="utf-8", newline="\n")
    (HERE / "corpus_v2_ref.txt").write_text("\n".join(c["ref"] for c in v2) + "\n", encoding="utf-8", newline="\n")

    # --- v1 tel qu'il a été appris (texte brut, sans le dictionnaire), même mesure
    v1 = []
    for s in v1_lore + v1_rep:
        c = {"s": s, "f": s, "d": s}
        v1.append(prepare(c, "v1"))
    CACHE_PH.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")

    B1, B2, B2t = bilan(v1, an, df_noms), bilan(principal, an, df_noms), bilan(v2, an, df_noms)
    Bl, Bj = bilan(pris_lore, an), bilan(pris_jeu, an)
    entrees = {w for c in v2 for w in mots_de(c["f"]) if w in mots_dico}
    reuse = collections.Counter(v for c in v2 for v in audio_v1.get(c["d"], ()))
    fac = et.get("brut_sur_rogne", 1.22)
    res = {
        "genere_par": "entrainement-voix/corpus_v2.py",
        "cible": {"minutes_par_voix": CIBLE_MIN, "reserve_minutes": RESERVE_MIN, "part_lore": PART_LORE,
                  "mesure": "minutes de parole de la voix moyenne des 12 voix v1 (silences de début et fin retirés)",
                  "arret": "la génération d'une voix s'arrête quand elle a 90 min gardées après contrôle ; "
                           "la réserve (à partir de reserve_premiere_ligne) ne sert qu'à compenser les rejets"},
        "reserve_premiere_ligne": len(principal) + 1,
        "etalonnage": et,
        "estimation_par_voix_90min": {v: round(B2["minutes_estimees"] * m / et["v1_min_moyenne"], 1)
                                      for v, m in et.get("v1_min_par_voix", {}).items()},
        "audio_brut_estime_minutes": {"principal": round(B2["minutes_estimees"] * fac, 1),
                                      "avec_reserve": round(B2t["minutes_estimees"] * fac, 1)},
        "candidats": {"repliques": len(jeu), "ecrites": len(ecrit), "lore_v1": len(lore_v1),
                      "lore_nouveau": len(lore_n), "ecartees": dict(raisons), "lore_ecarte_banc": dict(ecart_lore),
                      "plafonnees": dict(collections.Counter(c["bizarre"] for c in jeu if c["bizarre"])),
                      "bancs_passes_7_et_plus": bancs_nr7},
        "v2": {"phrases": len(principal), "minutes_estimees": B2["minutes_estimees"],
               "lore": {"phrases": len(pris_lore), "dont_v1": sum(1 for c in pris_lore if c["v1"]),
                        "minutes": Bl["minutes_estimees"]},
               "jeu": {"phrases": len(pris_jeu), "minutes": Bj["minutes_estimees"],
                       "ecrites": len(pris_ecrit), "imposees": len(pris_force),
                       "didascalies": sum(1 for c in pris_jeu if c.get("n"))},
               "reserve": {"phrases": len(reserve), "minutes": round(sum(c["dur"] for c in reserve) / 60, 1),
                           "lore": len(res_lore), "jeu": len(res_jeu)},
               "plafonnees_prises": dict(collections.Counter(c["bizarre"] for c in v2 if c.get("bizarre"))),
               "troll_pris": sum(1 for c in v2 if c.get("troll")),
               "entrees_du_dictionnaire_couvertes": len(entrees),
               "audio_v1_reutilisable_par_voix": dict(sorted(reuse.items()))},
        "mots_imposes": bilan_force,
        "avant_v1": B1, "apres_v2_90min": B2, "apres_v2_avec_reserve": B2t, "v2_lore": Bl, "v2_jeu": Bj,
        "refs_avec_tic": [{"ligne": i + 1, "ref_tic": c["f"]} for i, c in enumerate(v2) if c["ref"] != c["f"]],
        "cibles_par_phrase": [{"ligne": i + 1, "cibles": cp} for i, c in enumerate(v2) if (cp := cibles_sortie(c))],
    }
    (HERE / "corpus_v2_couverture.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8",
                                                    newline="\n")

    # --- résumé
    print(f"\nv2 : {len(principal)} phrases, ~{B2['minutes_estimees']} min (lore {len(pris_lore)} / "
          f"{Bl['minutes_estimees']} min, jeu {len(pris_jeu)} / {Bj['minutes_estimees']} min, dont {len(pris_ecrit)} "
          f"écrites et {len(pris_force)} imposées) + réserve {len(reserve)} phrases / "
          f"{res['v2']['reserve']['minutes']} min")
    print(f"v1 : {len(v1)} phrases, ~{B1['minutes_estimees']} min estimées ({et['v1_min_moyenne']} gardées, mesurées)")
    print(f"{'cible':<24}{'v1':>8}{'v2':>8}{'+rés.':>8}")
    lignes = [(g, B1["groupes_consonne_l_r"][g], B2["groupes_consonne_l_r"][g], B2t["groupes_consonne_l_r"][g])
              for g in GROUPES]
    lignes += [(g + " (mots)", B1["groupes_mots_porteurs"][g], B2["groupes_mots_porteurs"][g],
                B2t["groupes_mots_porteurs"][g]) for g in GROUPES[:5]]
    lignes += [(g, B1["nasale_b_p"][g], B2["nasale_b_p"][g], B2t["nasale_b_p"][g]) for g in NASALES_BP]
    lignes += [(g + " (mots)", B1["nasale_mots_porteurs"][g], B2["nasale_mots_porteurs"][g],
                B2t["nasale_mots_porteurs"][g]) for g in NASALES_BP]
    lignes += [("schwa ə", B1["schwa"], B2["schwa"], B2t["schwa"]), ("z", B1["z"], B2["z"], B2t["z"])]
    lignes += [(f"« {w} »", B1["petits_mots"][w], B2["petits_mots"][w], B2t["petits_mots"][w]) for w in PETITS_MOTS]
    lignes += [(f"interj. {w}", B1["interjections_faibles_phrases"][w], B2["interjections_faibles_phrases"][w],
                B2t["interjections_faibles_phrases"][w]) for w in sorted(INTERJ_FAIBLES)]
    for k, lab in [("tic_occurrences", "tic (mots)"), ("tic_phrases", "tic (phrases)"), ("tic_minutes", "tic (min)"),
                   ("interjections", "interjections"), ("questions", "questions"), ("exclamations", "exclamations"),
                   ("courtes_moins_25", "courtes (<25 car.)"), ("noms_distincts", "noms distincts"),
                   ("noms_lecture_decidee", "noms du dictionnaire"),
                   ("noms_part_des_occurrences_du_jeu", "part des noms du jeu")]:
        lignes.append((lab, B1[k], B2[k], B2t[k]))
    for lab, a, b, c in lignes:
        print(f"{lab:<24}{a:>8}{b:>8}{c:>8}")
    print(f"parts v2 : questions {B2['part_questions']:.0%}, exclamations {B2['part_exclamations']:.0%}, "
          f"courtes {B2['part_courtes']:.0%} (v1 : {B1['part_questions']:.0%}, {B1['part_exclamations']:.0%}, "
          f"{B1['part_courtes']:.0%})")
    print("mots imposés (candidates -> dans les 90 min / avec réserve) :")
    for nom, x in bilan_force.items():
        print(f"  {nom:<22}{x['candidates']:>6} -> {x['dans_les_90_min']:>3} / {x['avec_reserve']:>3}")
    print(f"audio v1 réutilisable (lignes par voix) : {dict(sorted(reuse.items()))}")


if __name__ == "__main__":
    main()
