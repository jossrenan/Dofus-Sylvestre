"""Fiche d'un PNJ et texte exact de ses messages, d'après les données du jeu publiées par DofusDB.

- Sexe : champ `gender` (1 = femme, 0 = homme ou valeur par défaut, 2 = esprit, objet ou créature).
  Pour un PNJ humanoïde (apparence `{1|…}`), le sexe est aussi codé dans l'apparence (peau paire
  = homme, impaire = femme) : 275 accords sur 275 mesurés, il sert de confirmation.
- Nature et carrure : apparence (`look`) ; taille en %.
- Texte exact : on cherche le message à partir de fragments du texte lu par l'OCR.

Usage retenu (DofusDB ne publie pas de conditions pour son API) : à la demande seulement, réponses
gardées en cache sur disque (tts-server/cache/, hors git), quelques requêtes par bulle au plus.
Les textes appartiennent à Ankama et restent en local.
"""

import hashlib
from concurrent.futures import ThreadPoolExecutor
import json
import threading
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.dofusdb.fr"
CACHE = Path(__file__).parent / "cache" / "dofusdb"
UA = {"User-Agent": "prototype-lecture-dialogues (usage personnel, cache local)"}
TIMEOUT = 4


def _get(path: str, params: list):
    """GET avec cache disque (clé = requête)."""
    url = f"{API}/{path}?" + urllib.parse.urlencode(params)
    f = cache_file(url)
    if f.exists():
        try:
            return json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            f.unlink(missing_ok=True)       # fichier abîmé (arrêt brutal) : on redemande
    data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=TIMEOUT))
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(f".{threading.get_ident()}.tmp")   # écriture atomique (requêtes en parallèle)
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(f)
    return data


def cache_file(url: str) -> Path:
    """Nom lisible + empreinte de la requête complète : deux requêtes longues ne partagent
    jamais le même fichier (avant, le nom était coupé à 180 caractères)."""
    readable = re.sub(r"[^\w]", "_", url[len(API):])[:100]
    return CACHE / f"{readable}_{hashlib.sha1(url.encode()).hexdigest()[:12]}.json"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z]", "", s)


def name_key(s: str) -> str:
    """Comparaison de noms : confusions classiques de l'OCR ramenées à une seule forme (comme la page)."""
    return norm(s).replace("rn", "m").replace("cl", "d").replace("vv", "w")


def lev_ratio(a: str, b: str) -> float:
    if not a or not b:
        return 1.0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1] / max(len(a), len(b))


def parse_look(look: str) -> dict:
    """« {1|30,2044|…|110} » -> nature, sexe d'après l'apparence, taille en %."""
    parts = (look or "").strip("{}").split("|")
    bone = parts[0] if parts else ""
    out = {"humanoide": bone == "1", "sexe_apparence": None, "taille": 100}
    if bone == "1" and len(parts) > 1:
        skin = parts[1].split(",")[0]
        if skin.isdigit() and int(skin) < 200:
            out["sexe_apparence"] = "F" if int(skin) % 2 else "M"
    if len(parts) > 3:
        m = re.match(r"\d+", parts[3])
        if m:
            out["taille"] = int(m.group())
    return out


# Âge seulement quand le nom le dit en toutes lettres (pas de supposition).
AGE_WORDS = {
    "âgé": ["vieux", "vieil", "vieille", "aieul", "aieule", "grandpere", "grandmere", "papi", "papy",
            "mamie", "meme", "pepe", "doyen", "doyenne", "vieillard", "ancetre"],
    "jeune": ["jeune", "enfant", "gamin", "gamine", "fillette", "garconnet", "bebe", "mioche", "petiot", "petiote"],
}


def age_from_name(name: str):
    """« Vieux Marin » -> ("âgé", "vieux") ; None si le nom ne dit rien de l'âge."""
    words = [norm(w) for w in re.split(r"[\s'’]+", name)]
    joined = norm(name)
    for age, keys in AGE_WORDS.items():
        for k in keys:
            if k in words or (k in ("grandpere", "grandmere") and k in joined):
                return age, k
    return None


def npc_profile(name: str):
    """Fiche du PNJ d'après son nom ; None si inconnu ou injoignable."""
    data = _get("npcs", [("name.fr", name), ("$limit", 20), ("$select[]", "id"), ("$select[]", "name"),
                         ("$select[]", "gender"), ("$select[]", "look"), ("$select[]", "dialogMessages")])
    entries = [n for n in data.get("data", []) if norm(n.get("name", {}).get("fr", "")) == norm(name)]
    if not entries and len(norm(name)) >= 5:
        # nom abîmé par l'OCR (« Draconiras ») : candidats qui commencent pareil, puis le plus proche
        head = re.match(r"[A-Za-z]{3}", name)
        if head:
            data = _get("npcs", [("name.fr[$regex]", "^" + head.group()), ("$limit", 50), ("$select[]", "id"),
                                 ("$select[]", "name"), ("$select[]", "gender"), ("$select[]", "look"),
                                 ("$select[]", "dialogMessages")])
            scored = sorted((lev_ratio(name_key(name), name_key(n["name"].get("fr", ""))), n["name"].get("fr", ""))
                            for n in data.get("data", []))
            if scored and scored[0][0] <= 0.25:
                entries = [n for n in data["data"] if n["name"].get("fr", "") == scored[0][1]]
    if not entries:
        return None
    votes, sizes, natures, messages = {}, [], set(), set()
    for n in entries:
        lk = parse_look(n.get("look", ""))
        g = n.get("gender")
        if lk["sexe_apparence"]:
            s = lk["sexe_apparence"]
        else:
            s = {1: "F", 0: "M?", 2: "N"}.get(g, "?")
        votes[s] = votes.get(s, 0) + 1
        sizes.append(lk["taille"])
        natures.add("humanoïde" if lk["humanoide"] else "esprit ou objet" if g == 2 else "créature")
        messages.update(m[0] for m in n.get("dialogMessages") or [] if m)
    best = max(votes, key=votes.get)
    sexe = {"F": "F", "M": "M", "M?": "M", "N": "", "?": ""}[best]
    return {
        "nom": entries[0]["name"]["fr"],
        "ids": [n["id"] for n in entries],
        "sexe": sexe,
        "sexe_sur": best in ("F", "M") and len(votes) == 1,
        "sexe_detail": "homme (probable : valeur par défaut possible)" if best == "M?" else
                       "esprit, objet ou créature" if best == "N" else {"F": "femme", "M": "homme"}.get(best, "inconnu"),
        "desaccord": len(votes) > 1,
        "nature": " / ".join(sorted(natures)),
        "taille": max(sizes),
        "age": (age_from_name(entries[0]["name"]["fr"]) or (None,))[0],
        "_messages": messages,
    }


def _fragments(text: str):
    """Suites de 3 mots consécutifs sans accent (l'OCR les lit mieux), à différents endroits du texte."""
    words = re.findall(r"[^\W\d_]+", text)
    frags, i = [], 0
    while i + 3 <= len(words) and len(frags) < 4:
        w = words[i:i + 3]
        if all(x.isascii() for x in w) and sum(map(len, w)) >= 10:
            frags.append(w); i += 3
        else:
            i += 1
    return frags


def npc_texts(profile):
    """Tous les messages du PNJ (id -> message), chargés par paquets de 50 en parallèle,
    puis gardés en cache disque : les bulles suivantes de ce PNJ ne coûtent plus de réseau."""
    ids = sorted(profile.get("_messages") or [])
    if not ids or len(ids) > 2000:
        return {}
    chunks = [ids[i:i + 50] for i in range(0, len(ids), 50)]
    fetch = lambda c: _get("npc-messages", [("id[$in][]", i) for i in c] + [("$limit", 50)])
    with ThreadPoolExecutor(max_workers=4) as pool:
        pages = list(pool.map(fetch, chunks))
    return {m["id"]: m for page in pages for m in page.get("data", [])}


def _closest(target: str, messages):
    """Meilleur message pour le texte lu : préfiltre par mots communs, puis distance d'édition."""
    tw = set(target.split())
    scored = []
    for m in messages:
        fr = norm(m.get("message", {}).get("fr", ""))
        if fr:
            scored.append((len(tw & set(fr.split())) / max(1, len(tw)), fr, m))
    scored.sort(key=lambda x: -x[0])
    best, best_d = None, 1.0
    for _, fr, m in scored[:8]:
        d = lev_ratio(target, fr)
        if len(target) >= 30 and len(fr) > len(target):   # bulle qui n'affiche que le début
            d = min(d, lev_ratio(target, fr[:len(target)]) + 0.05)
        if d < best_d:
            best, best_d = m, d
    return best, best_d


def find_message(text: str, profile=None):
    """Message exact correspondant au texte lu ; None si rien d'assez proche."""
    target = norm(text)
    if len(target) < 12:
        return None
    best, best_d = None, 1.0
    if profile:                       # PNJ connu : recherche locale dans tous ses messages
        best, best_d = _closest(target, npc_texts(profile).values())
    if best_d > 0.3:                  # PNJ inconnu ou message absent : recherche par fragments
        best, best_d = _find_by_fragments(text, target, profile)
    if not best or best_d > 0.3:
        return None
    return {"id": best["id"], "texte": fill_placeholders(best["message"]["fr"], text),
            "humeur": best.get("messageNpcMoodId"), "ecart": round(best_d, 3)}


# Les messages du jeu écrivent « #1 » à la place du nom du personnage du joueur.
PLACEHOLDER = re.compile(r"#\d")
_last_name = {"nom": ""}


def _words(t: str):
    return re.findall(r"[^\W_][\w'’-]*", t)


def player_name(game: str, ocr: str) -> str:
    """Nom du joueur lu par l'OCR à l'endroit du « #1 » : entre le mot qui le précède
    et celui qui le suit dans le message du jeu."""
    m = PLACEHOLDER.search(game)
    if not m:
        return ""
    before, after = _words(game[:m.start()]), _words(game[m.end():])
    ow = _words(ocr)
    near = lambda a, b: lev_ratio(norm(a), norm(b)) <= 0.34
    for i, w in enumerate(ow):
        if before and not near(w, before[-1]):
            continue
        start = i + 1 if before else 0
        if before and len(before) >= 2 and (i == 0 or not near(ow[i - 1], before[-2])):
            continue                                   # deux mots d'ancrage quand on les a
        for j in range(start + 1, min(start + 4, len(ow) + 1)):
            if (j == len(ow) and not after) or (j < len(ow) and after and near(ow[j], after[0])):
                return " ".join(ow[start:j])
    return ""


def fill_placeholders(game: str, ocr: str) -> str:
    """Remplace « #1 » par le nom lu dans la bulle ; à défaut, par le dernier nom trouvé ;
    sinon on retire le code et sa virgule (« Bonjour, #1. » -> « Bonjour. »)."""
    if not PLACEHOLDER.search(game):
        return game
    name = player_name(game, ocr) or _last_name["nom"]
    if name:
        _last_name["nom"] = name
        return PLACEHOLDER.sub(name, game)
    out = re.sub(r"^[\s,]+", "", re.sub(r"\s*,?\s*#\d", "", game))
    return out[:1].upper() + out[1:]


def _find_by_fragments(text, target, profile):
    best, best_d = None, 1.0
    for words in _fragments(text):
        rx = r"[^A-Za-z]+".join(re.escape(w) for w in words)   # espaces, ponctuation, retours à la ligne
        data = _get("npc-messages", [("message.fr[$regex]", rx), ("$limit", 10)])
        for m in data.get("data", []):
            if profile and profile["_messages"] and m["id"] not in profile["_messages"]:
                continue
            fr = norm(m.get("message", {}).get("fr", ""))
            d = lev_ratio(target, fr)
            if len(target) >= 30 and len(fr) > len(target):   # bulle qui n'affiche que le début
                d = min(d, lev_ratio(target, fr[:len(target)]) + 0.05)
            if d < best_d:
                best, best_d = m, d
        if best_d < 0.1:
            break
    return best, best_d


def identify(name: str, text: str):
    out = {"pnj": None, "message": None}
    t = time.time()
    try:
        prof = npc_profile(name) if name else None
        if prof:
            out["pnj"] = {k: v for k, v in prof.items() if not k.startswith("_")}
        if text:
            out["message"] = find_message(text, prof)
    except Exception as e:  # réseau coupé, API changée : la page continue avec l'OCR seul
        out["erreur"] = str(e)[:120]
    out["duree"] = round(time.time() - t, 2)
    return out
