"""Réunit les corpus de plusieurs voix (donnees/<voix>/metadata.csv, faits par generer.py) en un seul
corpus à plusieurs voix pour Piper : donnees/<nom>/metadata.csv, lignes « <voix>/wav/<fichier>|<voix>|<texte> ».

    python assembler.py groupe javert charles jane …
Les chemins sont relatifs à donnees/ (à passer en --data.audio_dir).
"""
import sys
from pathlib import Path

ICI = Path(__file__).parent / "donnees"
nom, voix = sys.argv[1], sys.argv[2:]
lignes, compte = [], {}
for v in voix:
    meta = ICI / v / "metadata.csv"
    rows = [l.split("|", 1) for l in meta.read_text(encoding="utf-8").splitlines() if "|" in l] if meta.exists() else []
    for wav, texte in rows:
        lignes.append(f"{v}/wav/{wav}|{v}|{texte}")
    compte[v] = len(rows)
out = ICI / nom
out.mkdir(parents=True, exist_ok=True)
(out / "metadata.csv").write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")
print(f"{len(lignes)} phrases, {len(voix)} voix -> {out / 'metadata.csv'}")
for v, n in compte.items():
    print(f"  {v} : {n}")
