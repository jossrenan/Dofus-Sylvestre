"""Matière première du « parcours détaillé » : pour chaque quête de l'aventure principale, son résumé,
ses objectifs (PNJ, monstres et lieux nommés) et les répliques des PNJ qui s'y rattachent.

Sortie : sources/_parcours/<id>.md, en local seulement (exclu de git) : ce sont des textes d'Ankama,
lus pour écrire le parcours avec nos propres mots, jamais publiés tels quels.

Données : DofusDB (à la demande, réponses en cache dans tts-server/cache/, voir tts-server/dofusdb.py).
Rattacher une réplique à une quête : DofusDB ne le dit pas. Mais les textes d'une quête ont été écrits
ensemble, leurs numéros se suivent : on prend les répliques (de tous les PNJ, index local) dont le numéro
de texte tombe dans la plage des objectifs de la quête, un peu élargie.

Usage :  python sources/parcours_quetes.py 2192 2193 ...      (ids de quêtes)
"""
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tts-server"))
import dofusdb as D  # noqa: E402

D.TIMEOUT = 20
OUT = ROOT / "sources" / "_parcours"
MARGE = 300          # élargissement de la plage de textes de la quête
KINDS = {"npc": "npcs", "monster": "monsters", "map": "maps", "item": "items", "subarea": "subareas"}
_names = {}


def nom(kind, i):
    k = (kind, i)
    if k not in _names:
        try:
            d = D._get(f"{KINDS[kind]}/{i}", [])
            n = d.get("name", {}).get("fr") if isinstance(d.get("name"), dict) else None
            if kind == "map" and not n:
                n = nom("subarea", d["subareaId"]) if d.get("subareaId") else f"carte {i}"
        except Exception:
            n = f"{kind} {i}"
        _names[k] = n
        time.sleep(0.1)
    return _names[k]


def resolve(t):
    return re.sub(r"\{(npc|monster|map|item|subarea),(\d+)\}", lambda m: nom(m.group(1), int(m.group(2))), t or "")


def textes(msg_ids):
    """id de message -> texte français, par paquets de 50."""
    out = {}
    ids = sorted(msg_ids)
    for i in range(0, len(ids), 50):
        part = ids[i:i + 50]
        r = D._get("npc-messages", [("id[$in][]", x) for x in part] + [("$limit", 50)])
        for m in r.get("data", []):
            out[m["id"]] = (m.get("message") or {}).get("fr", "")
        time.sleep(0.2)
    return out


def quete(qid):
    q = D._get(f"quests/{qid}", [])
    lignes = [f"# {qid} · {q['name']['fr']} (niv. {q.get('levelMin')}–{q.get('levelMax')})",
              f"Après : {', '.join(re.findall(r'Qf=(\\d+)', q.get('startCriterion', ''))) or '—'}", ""]
    tids = []
    for st in q.get("steps", []):
        lignes += [f"> {resolve(st.get('description', {}).get('fr', ''))}", ""]
        objs = D._get("quest-objectives", [("stepId", str(st["id"])), ("$limit", 80)]).get("data", [])
        for o in objs:
            lignes.append(f"- {resolve((o.get('text') or {}).get('fr', ''))}")
            p0 = (o.get("parameters") or {}).get("parameter0") or 0
            if o.get("typeId") == 0 and p0 > 1000:
                tids.append(p0)
        time.sleep(0.2)
    if tids:
        # cœur de la quête : les numéros proches de la médiane (quelques objectifs réutilisent un vieux texte)
        tids.sort(); med = tids[len(tids) // 2]
        coeur = [t for t in tids if abs(t - med) <= 2500]
        lo, hi = min(coeur) - MARGE, max(coeur) + MARGE
        hits = []      # (numéro de texte, id du message, nom du PNJ)
        for n in D._index["npcs"]:
            for m in n.get("dialogMessages") or []:
                if m and lo <= m[1] <= hi:
                    hits.append((m[1], m[0], (n.get("name") or {}).get("fr", "?")))
        txt = textes({h[1] for h in hits})
        lignes += ["", f"## Répliques (textes {lo}–{hi}, {len(hits)})"]
        for tid, mid, who in sorted(hits):
            lignes.append(f"- [{tid}] {who} : {txt.get(mid, '')}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{qid}.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return q["name"]["fr"]


if __name__ == "__main__":
    D.build_index()
    for a in sys.argv[1:]:
        print(a, quete(int(a)), flush=True)
