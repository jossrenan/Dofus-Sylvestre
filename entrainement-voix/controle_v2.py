"""Contrôle des enregistrements v2 (voir corpus_v2.md, « Ce qui reste à faire ») : ce que Whisper doit entendre pour
qu'une prise soit gardée. Partagé par mesurer_maitre.py (mesure de la voix maître) et generer_v2.py (génération).

- cer(ref, hyp) : erreurs par lettre, sans espaces ni accents (même mesure que generer.py v1).
- mot_entendu(mot_ref, sons, hyp) : le mot visé pour un son faible est-il entendu, avec son groupe écrit ?
  On cherche dans la transcription le passage (1 à 3 mots collés) le plus proche du mot ; il doit être proche
  (au plus ~1 lettre sur 4 de différence) ET contenir le groupe visé écrit (« cl » pour kl, « mb » pour ɔ̃b…) :
  « boucrier » pour « bouclier » échoue, « Écaflipe » pour « Ecaflip » passe, un mot avalé échoue.
- interjection_entendue(nom, hyp) : Râh, hic, Ouâ, Heum, Pfeuh, avec les graphies que Whisper leur donne.
"""
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tts-server"))
from clarte_auto import norm_words  # noqa: E402

# Graphies d'un son faible dans un mot (corpus_v2.py, ORTHO), en lettres sans accents.
ORTHO = {"kl": r"(?:c|k|q|ck)h?l", "bl": "bl", "pl": "pl", "ɡl": "gl", "fl": "(?:f|ph)l", "kʁ": r"(?:c|k|q|ck)h?r",
         "bʁ": "br", "pʁ": "pr", "tʁ": "th?r", "dʁ": "dr", "ɡʁ": "gr", "fʁ": "(?:f|ph)r"}
for _n in ("ɑ̃", "ɔ̃", "ɛ̃", "œ̃"):
    for _c in "bp":
        ORTHO[_n + _c] = "[nm]" + _c

# Ce que Whisper écrit pour une interjection bien dite (vu sur la voix maître et le modèle v1).
INTERJECTIONS = {
    "Râh": r"r+h?a+h*",                       # « Ah » seul ne compte pas : le r est ce qu'on veut entendre
    # « Ike », « ic », « ik », « Ick » (vus sur 4 voix maîtres) : le hoquet est dit, Whisper perd le h muet
    "hic": r"h?i+(?:ck?|k)e?s?|h?ips?|yps",
    "Ouâ": r"(?:ou|w)a+h*|oua+i?s?|wa+|w+o+w+",       # « Wow » : la voix dit bien [wa…]
    "Heum": r"h?e+u+m+|h+u+m+|hm+|h?e+m+",
    "Pfeuh": r"p+f+e*u*h*|p+e+u+h+|p+f+",            # « Feu » ne compte pas : le p est ce qu'on veut entendre
}


# « Ick », « Ike », « ic » (hic) et « Wow » (Ouâ) : graphies de Whisper pour une interjection bien dite, retirées aussi.
# Whisper écrit rarement les interjections (il les traite comme des hésitations) : « Râh, encore un bouftou »
# devient « Encore un bouftou » même quand la voix dit « Râh ». Pour la mesure par lettre, elles sont retirées des
# deux côtés ; qu'elles soient bien dites se juge à l'oreille (ou par le temps avant le premier mot, voir
# mesurer_maitre.py).
_INTERJ = re.compile(r"(?<![^\W\d_])(?:r+h?[aâ]+h*|hic+|hips?|h?i+(?:ck?|k)e?s?|yps|ou[aâ]+h?|w+a+h*|w+o+w+|h?e+u+m+|h+u+m+|hm+"
                     r"|p+f+e*u*h*|p+e+u+h+)"
                     r"(?![^\W\d_])[,!?.…]*", re.IGNORECASE)


def sans_interjections(t: str) -> str:
    return _INTERJ.sub(" ", t)


def lettres(t: str) -> str:
    return "".join(norm_words(t))


def lev(a, b) -> int:
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (x != y))
    return d[-1]


def cer(ref: str, hyp: str, interjections: bool = False) -> float:
    """Erreurs par lettre (sans espaces ni accents) : Whisper écrit mal Hélioboros, mais l'entend.
    interjections=False : les interjections sont retirées des deux textes avant la mesure."""
    if not interjections:
        ref, hyp = sans_interjections(ref), sans_interjections(hyp)
    a, b = lettres(ref), lettres(hyp)
    return lev(a, b) / max(1, len(a))


def _fenetres(mots, n_max=3):
    for i in range(len(mots)):
        for n in range(1, n_max + 1):
            if i + n <= len(mots):
                yield "".join(mots[i:i + n])


def muet(w: str) -> str:
    return re.sub(r"(?:ent|es|s|x|e|t)$", "", w) if len(w) > 4 else w


def mot_entendu(mot_ref: str, sons, hyp: str):
    """(entendu, passage) : le passage de la transcription le plus proche du mot, et s'il porte chaque son visé."""
    cible = lettres(mot_ref)
    if not cible:
        return True, ""
    # l'élision (« d'ambre », « l'ombre ») : Whisper peut l'écrire ou non, on compare au mot seul
    seul = norm_words(mot_ref)[-1] if len(norm_words(mot_ref)) > 1 and len(norm_words(mot_ref)[0]) == 1 else cible
    mots = norm_words(hyp)
    best, best_d = "", 10 ** 9
    for f in _fenetres(mots):
        for c in {cible, seul}:
            # fins muettes (« tremble » / « tremblent », « bouclier » / « boucliers ») : comparées sans elles
            dd = min(lev(c, f), lev(muet(c), muet(f))) / max(1, len(c))
            if dd < best_d:
                best, best_d = f, dd
    if best_d > 0.26:
        return False, best
    for s in sons:
        if s in ORTHO and not re.search(ORTHO[s], best):
            return False, best
    return True, best


def interjection_entendue(nom: str, hyp: str) -> bool:
    motif = INTERJECTIONS[nom]
    return any(re.fullmatch(motif, w) for w in norm_words(hyp))


def compte_mot(mot: str, t: str) -> int:
    return sum(1 for w in norm_words(t) if w == mot)


def sans_accents(t: str) -> str:
    t = unicodedata.normalize("NFD", t)
    return "".join(c for c in t if unicodedata.category(c) != "Mn")
