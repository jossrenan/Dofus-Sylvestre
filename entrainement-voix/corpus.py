"""Phrases d'entraînement : tirées du livret (sources/site/content.json), notre propre texte,
plein de noms du jeu. Une phrase par ligne dans corpus.txt.

    python entrainement-voix/corpus.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "sources/site/content.json").read_text(encoding="utf-8"))
parts = []
for p in d["parts"]:
    for c in p["chapters"]:
        h = re.sub(r"<(table|svg|figure)[\s\S]*?</\1>", " ", c["html"])
        h = re.sub(r"</(h2|h3|li|td|th|p)>", ". ", h)          # un titre ne se colle pas à la phrase suivante
        parts.append(html.unescape(re.sub(r"<[^>]+>", " ", h)))
t = re.sub(r"\s+", " ", " ".join(parts).replace(" ", " "))
t = re.sub(r"([.!?…])\s*\.", r"\1", t)
seen, out = set(), []
for s in re.findall(r"[^.!?…]+[.!?…]+", t):
    s = s.strip(" .")
    s = s + "." if s and s[-1] not in "!?…" else s
    # pas de chiffres (lus de façon variable), ni de parenthèses, ni de sigles, ni de marque « fan »
    if 25 <= len(s) <= 180 and not re.search(r"\d|\bfan\b|[()\[\]|]|chapitre|[A-Z]{3,}", s) and s not in seen:
        seen.add(s)
        out.append(s)
(Path(__file__).parent / "corpus.txt").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
print(len(out), "phrases,", sum(map(len, out)), "caractères")
